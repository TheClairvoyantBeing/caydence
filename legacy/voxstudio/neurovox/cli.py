"""NeuroVox Studio Command-Line Interface."""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from core.chunker import chunk_text
from core.script_engine import ScriptParser
from core.audio_engine import AudioDucker, LoudnessMaster
from voice.profiler import VoiceProfiler
from project.manager import ProjectManager

def main():
    print("================================================================")
    print(" NeuroVox Studio — Generative Audio Drama & Voice Cloning Suite")
    print("================================================================")
    if len(sys.argv) < 2:
        print("Commands:")
        print("  chunk <text_file>       Analyze and chunk script for zero-OOM TTS")
        print("  parse <script_file>     Parse multi-speaker script with emotions")
        print("  profile <duration> <snr>Test reference audio quality gate")
        return

    cmd = sys.argv[1].lower()
    if cmd == "chunk" and len(sys.argv) > 2:
        p = Path(sys.argv[2])
        if p.exists():
            chunks = chunk_text(p.read_text(encoding="utf-8"))
            print(f"Divided into {len(chunks)} OOM-safe TTS chunks:")
            for i, c in enumerate(chunks, 1):
                print(f"  [{i}] ({len(c.split())} words) {c}")

    elif cmd == "profile" and len(sys.argv) > 3:
        duration = float(sys.argv[2])
        snr = float(sys.argv[3])
        res = VoiceProfiler.analyze_audio_quality(duration, snr)
        print("Quality Profiler Result:", res)

if __name__ == "__main__":
    main()
