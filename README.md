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
