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

## Repository Standardization

This repository was standardized on 2026-09-05 under the ownership of [TheClairvoyantBeing](https://github.com/TheClairvoyantBeing).

### Changes applied

- Added a consistent `.gitignore` hygiene section covering IDE metadata (`.idea/`, `.vscode/`), Python caches, Node dependencies, build output, virtual environments, coverage output, `.env` files, and `reviews.md`.
- Ensured `requirements.txt` exists. Existing dependency declarations were preserved; repositories without detected Python dependencies contain a clearly marked placeholder.
- Standardized the repository license to the GNU Affero General Public License v3 (AGPLv3), with TheClairvoyantBeing as the copyright holder. AGPLv3 requires corresponding source to remain available when covered software is distributed or provided as a network service.
- This section records the repository-level maintenance changes; existing project-specific setup, usage, architecture, and development documentation remains above.
