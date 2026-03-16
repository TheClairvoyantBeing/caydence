import traceback
import sys
from pathlib import Path

print(f"Python: {sys.version}")
print(f"Executable: {sys.executable}")
print(f"Path: {sys.path}")

try:
    print("Attempting import from chatterbox.tts_turbo import ChatterboxTurboTTS...")
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    print("✅ SUCCESS: Import works!")
    
    print("Attempting instantiation...")
    model = ChatterboxTurboTTS.from_pretrained(device="cpu")
    print("✅ SUCCESS: Model loaded on CPU!")
except ImportError as e:
    print(f"❌ IMPORT ERROR: {e}")
    traceback.print_exc()
except Exception as e:
    print(f"❌ RUNTIME ERROR: {e}")
    traceback.print_exc()
