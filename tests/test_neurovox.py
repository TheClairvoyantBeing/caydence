"""Automated Test Suite for NeuroVox Studio."""
import unittest
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent / "neurovox"
sys.path.insert(0, str(BASE_DIR))

from core.chunker import chunk_text
from core.script_engine import ScriptParser
from core.audio_engine import AudioDucker, LoudnessMaster, AudioStitcher
from voice.profiler import VoiceProfiler
from project.manager import ProjectManager

class TestNeuroVox(unittest.TestCase):
    def test_chunker_prevents_oom(self):
        long_text = "This is a sentence. " * 50
        chunks = chunk_text(long_text, max_words=25)
        self.assertTrue(len(chunks) > 5)
        for c in chunks:
            self.assertTrue(len(c.split()) <= 30)

    def test_script_parsing(self):
        raw = """
        NARRATOR: It was a dark and stormy night.
        ELENA: [whispers] Did you hear that sound in the attic?
        MARCUS: [terrified] Do not go up there!
        """
        turns = ScriptParser.parse_script(raw)
        self.assertEqual(len(turns), 3)
        self.assertEqual(turns[0]["speaker"], "NARRATOR")
        self.assertEqual(turns[1]["speaker"], "ELENA")
        self.assertEqual(turns[1]["emotion"], "whispers")
        self.assertEqual(turns[2]["speaker"], "MARCUS")
        self.assertEqual(turns[2]["emotion"], "terrified")

    def test_audio_ducking_gain(self):
        ducker = AudioDucker(ducking_db=-18.0)
        active_gain = ducker.get_ducked_gain(is_voice_active=True)
        idle_gain = ducker.get_ducked_gain(is_voice_active=False)
        self.assertAlmostEqual(active_gain, 0.1259, places=3)
        self.assertEqual(idle_gain, 1.0)

    def test_loudness_target_ebur128(self):
        gain_adj = LoudnessMaster.calculate_normalization_gain(integrated_lufs=-22.5)
        self.assertEqual(gain_adj, 8.5)

    def test_voice_profiler(self):
        good = VoiceProfiler.analyze_audio_quality(duration_sec=7.5, estimated_snr_db=24.0)
        self.assertTrue(good["suitable_for_cloning"])

        bad = VoiceProfiler.analyze_audio_quality(duration_sec=2.0, estimated_snr_db=12.0)
        self.assertFalse(bad["suitable_for_cloning"])
        self.assertEqual(len(bad["issues"]), 2)

    def test_srt_generation(self):
        turns = [
            {"speaker": "NARRATOR", "emotion": "neutral", "text": "Welcome to the story."},
            {"speaker": "ELENA", "emotion": "whisper", "text": "Hurry up!"}
        ]
        tmp_dir = Path(__file__).resolve().parent / "tmp_test_proj"
        pm = ProjectManager(tmp_dir)
        srt = pm.generate_srt_subtitles(turns)
        self.assertIn("-->", srt)
        self.assertIn("Welcome to the story.", srt)
        self.assertIn("[ELENA]: Hurry up!", srt)
        # Cleanup
        if (tmp_dir / "project.json").exists():
            (tmp_dir / "project.json").unlink()
        if tmp_dir.exists():
            tmp_dir.rmdir()

if __name__ == "__main__":
    unittest.main()
