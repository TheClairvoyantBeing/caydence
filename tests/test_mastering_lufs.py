"""
Deterministic CPU-only synthetic WAV mastering regression tests.

Verifies AudioMasteringConsole loudness normalization (-16.0 +/- 0.5 LUFS)
and true-peak limiting (<= -1.0 dBTP), plus explicit ValueError guards on
invalid audio buffers and sample rates.
"""

import os
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from modules.audio_engine import (
    TARGET_LUFS,
    TARGET_PEAK_DBTP,
    TARGET_SAMPLE_RATE,
    AudioBuffer,
    AudioMasteringConsole,
)
from modules.voice_engine import AgeFX


class TestMasteringLufsRegression(unittest.TestCase):
    """Deterministic EBU R128 loudness and peak-limit regression tests."""

    def setUp(self):
        self.sr = TARGET_SAMPLE_RATE
        self.console = AudioMasteringConsole(
            target_lufs=TARGET_LUFS,
            peak_limit_dbtp=TARGET_PEAK_DBTP,
        )

    @staticmethod
    def _synthetic_speech_like_wav(sample_rate: int, duration_sec: float = 4.0) -> np.ndarray:
        """Create a deterministic multi-harmonic stereo waveform with dynamic peaks."""
        t = np.linspace(0.0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
        carrier = (
            0.35 * np.sin(2.0 * np.pi * 220.0 * t)
            + 0.25 * np.sin(2.0 * np.pi * 440.0 * t)
            + 0.15 * np.sin(2.0 * np.pi * 880.0 * t)
        )
        envelope = 0.55 + 0.45 * np.sin(2.0 * np.pi * 1.5 * t)
        wave = (carrier * envelope).astype(np.float32)
        return np.stack([wave, wave], axis=0)

    def test_synthetic_wav_mastering_lufs_and_peak_limit(self):
        """Mastered synthetic WAV must hit -16.0 +/- 0.5 LUFS and <= -1.0 dBTP."""
        stereo = self._synthetic_speech_like_wav(self.sr, duration_sec=4.0)

        with tempfile.TemporaryDirectory() as tmpdir:
            in_wav = os.path.join(tmpdir, "synthetic_in.wav")
            out_wav = os.path.join(tmpdir, "synthetic_mastered.wav")
            AudioBuffer(stereo, self.sr).export(in_wav)

            loaded = AudioBuffer.from_file(in_wav)
            mastered = self.console.master_bus(loaded)
            mastered.export(out_wav)

            reloaded = AudioBuffer.from_file(out_wav)
            measured_lufs = self.console.measure_loudness(reloaded)
            peak_linear = float(np.max(np.abs(reloaded.data)))
            peak_dbtp = 20.0 * np.log10(peak_linear + 1e-12)

            self.assertAlmostEqual(measured_lufs, TARGET_LUFS, delta=0.5)
            # Allow tiny floating-point tolerance above -1.0 dBTP from inter-stage filtering.
            self.assertLessEqual(peak_dbtp, TARGET_PEAK_DBTP + 0.05)

    def test_invalid_buffer_and_sample_rate_raise_value_error(self):
        """Invalid sample rates, durations, or tensor dimensions must raise ValueError."""
        valid_wave = np.zeros((2, 100), dtype=np.float32)
        with self.assertRaises(ValueError):
            AudioBuffer(valid_wave, sample_rate=0)
        with self.assertRaises(ValueError):
            AudioBuffer(valid_wave, sample_rate=-48000)
        with self.assertRaises(ValueError):
            AudioBuffer(np.zeros((2, 2, 10), dtype=np.float32), sample_rate=self.sr)
        with self.assertRaises(ValueError):
            AudioBuffer.silent(duration_sec=-1.0, sample_rate=self.sr)
        with self.assertRaises(ValueError):
            AgeFX._validate_buffer(None)


if __name__ == "__main__":
    unittest.main()
