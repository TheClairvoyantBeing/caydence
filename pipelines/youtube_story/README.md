# Wisper

> YouTube Story Pipeline — Enterprise Edition 🎙️🚀

Wisper is an autonomous automation suite designed to draft and synthesize stories for YouTube. It uses a modular pipeline including project management, script generation, and voice synthesis.

## ✨ Features
- **Project Management:** Organized storage and metadata tracking for every story.
- **Autonomous Scripting:** LLM-powered script generation from simple ideas.
- **Voice Synthesis:** Professional voiceover generation (male/female support).
- **Batch Processing:** Handle multiple stories at once via JSON configuration.

## 🛠️ Tech Stack
- **Language:** Python 3.11
- **Key Modules:** ProjectManager, ScriptGenerator, VoiceSynthesizer
- **OS:** Windows / macOS support

## 📦 Installation
```bash
# Setup virtual environment
python -m venv venv
./venv/Scripts/activate

# Install dependencies
pip install -r requirements.txt
```

## 🚀 Usage
```bash
python main.py generate --title "Future of AI" --idea "How AI will change programming" --gender male
```

## 📄 License
This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

## Repository Standardization

This repository was standardized on 2026-09-05 under the ownership of [TheClairvoyantBeing](https://github.com/TheClairvoyantBeing).

### Changes applied

- Added a consistent `.gitignore` hygiene section covering IDE metadata (`.idea/`, `.vscode/`), Python caches, Node dependencies, build output, virtual environments, coverage output, `.env` files, and `reviews.md`.
- Ensured `requirements.txt` exists. Existing dependency declarations were preserved; repositories without detected Python dependencies contain a clearly marked placeholder.
- Standardized the repository license to the GNU Affero General Public License v3 (AGPLv3), with TheClairvoyantBeing as the copyright holder. AGPLv3 requires corresponding source to remain available when covered software is distributed or provided as a network service.
- This section records the repository-level maintenance changes; existing project-specific setup, usage, architecture, and development documentation remains above.
