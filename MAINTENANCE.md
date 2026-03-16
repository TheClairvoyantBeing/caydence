# Wisper Pipeline Maintenance Guide

## Current Status
- **Fixed**: Unicode encoding crashes in Windows.
- **Fixed**: Chatterbox constructor missing arguments via `from_pretrained` factory fix.
- **Pending**: FFmpeg requires a manual terminal restart after `setup.bat`.

## Required Directory Structure
1. `/src` - Core logic (config, generator, manager, synthesizer, utils).
2. `/projects` - Generated content (auto-created).
3. `main.py` - Root execution script.
4. `.env` - Credentials (MUST be manually created).

## Deployment Steps
1. Delete `diagnose_tts.py` and `synthesis_error.log`.
2. Update `src/utils.py` and `src/synthesizer.py` with the provided code.
3. Run `./setup.bat`.
4. **RESTART YOUR TERMINAL**.
5. Run `python main.py generate --title "Test" --idea "A ghost in the machine"`.
