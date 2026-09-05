# VoxStudio

> **Autonomous Generative Audio Drama & Zero-Shot Voice Cloning Suite**

---

## Features

- ðŸŽ­ **Multi-Speaker Narrative Parsing:** Parses scripts into speaker turns with fine-grained emotion tags (`[whispers]`, `[terrified]`, `[sighs]`).
- ðŸŒŠ **Flow-Matching Zero-Shot Voice Cloning:** Supports state-of-the-art F5-TTS and Chatterbox-TTS models with 5-10 second audio reference matching.
- ðŸ“ **Zero-OOM Linguistic Chunking:** Tokenizes long stories into 15-25 word segments, eliminating CUDA Out-of-Memory crashes on 6GB-8GB GPUs.
- ðŸŽšï¸ **Autonomous Audio Mastering:** Equal-power crossfading at boundaries, dynamic `-18 dB` music ducking under voiceover, and EBU R128 (`-14 LUFS`) broadcast loudness normalization.
- ðŸ“‹ **Automated Subtitle Generation:** Auto-generates synchronized SRT/VTT subtitle files for YouTube distribution.

---

## Quick Start

Run automated tests:
```bash
python -m unittest discover -s tests -p "test_*.py"
```