import traceback
import sys
import os

def log(msg):
    # ASCII safe logging
    print(msg.encode('ascii', 'ignore').decode('ascii'))

log(f"Python: {sys.version}")
log(f"Executable: {sys.executable}")

try:
    log("Attempting import: from chatterbox.tts_turbo import ChatterboxTurboTTS")
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    log("SUCCESS: Import works!")
    
    log("Attempting instantiation: ChatterboxTurboTTS.from_pretrained(device='cpu')")
    # This might trigger HF downloads
    model = ChatterboxTurboTTS.from_pretrained(device="cpu")
    log("SUCCESS: Model loaded on CPU!")
except ImportError as e:
    log(f"IMPORT ERROR: {type(e).__name__} - {str(e)}")
    traceback.print_exc()
except Exception as e:
    log(f"RUNTIME ERROR: {type(e).__name__} - {str(e)}")
    traceback.print_exc()
