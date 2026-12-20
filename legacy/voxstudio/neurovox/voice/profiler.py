"""Reference Audio Quality Profiler (VAD & SNR Analysis)."""
import math

class VoiceProfiler:
    @staticmethod
    def analyze_audio_quality(duration_sec: float, estimated_snr_db: float) -> dict:
        """
        Evaluates reference audio clip for zero-shot voice cloning.
        Recommends minimum 5.0s length and >= 20 dB SNR.
        """
        is_duration_ok = duration_sec >= 4.5
        is_snr_ok = estimated_snr_db >= 18.0
        is_clean = is_duration_ok and is_snr_ok

        issues = []
        if not is_duration_ok:
            issues.append(f"Audio duration ({duration_sec:.1f}s) too short; recommended >= 5.0s")
        if not is_snr_ok:
            issues.append(f"Signal-to-Noise ratio ({estimated_snr_db:.1f} dB) below optimal threshold (18 dB)")

        return {
            "duration_sec": round(duration_sec, 2),
            "snr_db": round(estimated_snr_db, 1),
            "suitable_for_cloning": is_clean,
            "issues": issues
        }
