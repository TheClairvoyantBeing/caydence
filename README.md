# YouTube Story Pipeline — ENTERPRISE EDITION 🎙️🚀

A professional-grade system designed for autonomous, mass-production of high-fidelity YouTube story content. Powered by **NVIDIA Nemotron-3 Super** (120B) and **Chatterbox Turbo**.

---

## 🛠️ System Requirements
- **OS**: Windows 10/11
- **Python**: **3.11** (MANDATORY)
- **Audio**: **FFmpeg** (Required for audio processing)
- **GPU**: NVIDIA GPU with CUDA (Highly recommended for speed)

---

## 🏗️ Installation & Setup

### 🚀 **MANDATORY: Use Python 3.11**
This project **will not work** with Python 3.12, 3.13, or 3.14. You must use 3.11.

### 1. The Pro Setup
Run the setup script. It automates **FFmpeg**, **Python 3.11**, and all **Library** dependencies via WinGet:
```powershell
./setup.bat
```

### 🏃 **How to Run Correctly**
After running setup, you **MUST** activate the virtual environment every time you open a new terminal:
```powershell
# In PowerShell:
.\venv\Scripts\activate

# Your terminal should now show (venv) at the start of the line.
# Then run:
python main.py ...
```

### 🔊 **Troubleshooting FFmpeg**
If you see a warning: `Couldn't find ffmpeg or avconv`:
1. Ensure you ran `./setup.bat`.
2. **Restart your terminal** (Close and reopen VS Code or PowerShell).
3. Verify by typing `ffmpeg -version`.

---

### 2. Configure Credentials
1. Add your `NVIDIA_API_KEY` to the `.env` file.
2. **Chatterbox Requirement**: This model requires a [Hugging Face User Access Token](https://huggingface.co/settings/tokens).
   - Create a token (Read access).
   - Add `HF_TOKEN=your_token_here` to your `.env` file.
   - (Optional) Run `huggingface-cli login` in your terminal.

### 🗑️ Uninstallation
If you need to wipe the system and virtual environment:
```powershell
./uninstall.bat
```
*(Requires double confirmation for safety)*

---

## 🚀 Autonomous & Manual Commands

### 🌟 [NEW] Autonomous Batch Processing
Process multiple stories end-to-end without lifting a finger. 
1. Create a `tasks.json`:
   ```json
   [
     {"title": "The Attic Whisperer", "idea": "A short story about a child who talks to the shadows."},
     {"title": "The Red Lighthouse", "idea": "Psychological horror about a lighthouse keeper who sees ships that aren't there."}
   ]
   ```
2. Run the batch:
   ```bash
   python main.py batch tasks.json --gender male --duration 30
   ```

### 🧠 Direct Generation (Idea to Audio)
Draft and synthesize a single story autonomously:
```bash
python main.py generate --title "The Echo" --idea "A man finds a phone that calls his past self." --duration 10 --gender female
```

### 📁 Script Injection (Manual Process)
Turn your existing `.txt` scripts into full YouTube-ready projects:
```bash
python main.py from-script C:\MyScripts\dark_forest.txt --gender male
```

### 🎙️ Manual Synthesis
Re-generate audio for any specific project ID:
```bash
python main.py synthesize --id 1 --gender female
```

---

## 💎 Enterprise Features
- **FFmpeg Integration**: Automatic detection and installation via WinGet.
- **Progress Tracking**: Real-time progress bars (`tqdm`) for Section Drafting, Voice Synthesis, and Stitching.
- **Failsafe System**: Triple-retry logic for API failures and automatic silence injection to prevent pipeline crashes.
- **Narrative Knowledge**: Nemotron is natively aware of Chatterbox's paralinguistic tags (`[laugh]`, `[gasp]`, `[sigh]`) and uses them strategically.
- **GPU Optimized**: Auto-detects CUDA; falls back gracefully to CPU if necessary.

*Designed for high-scale, zero-downtime content creation.*
