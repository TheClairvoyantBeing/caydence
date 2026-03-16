import os
import torch
import torchaudio
import time
import sys
from pydub import AudioSegment
from tqdm import tqdm
from .utils import logger

try:
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    HAS_CHATTERBOX = True
except ImportError:
    HAS_CHATTERBOX = False

class VoiceSynthesizer:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = None
        
        if not HAS_CHATTERBOX:
            logger.error("Chatterbox-TTS not installed.")
            return

        try:
            # Explicitly using from_pretrained to avoid __init__ missing arguments
            token = os.getenv("HF_TOKEN")
            self.model = ChatterboxTurboTTS.from_pretrained(device=self.device, token=token)
            logger.info(f"✅ Chatterbox loaded on {self.device}")
        except Exception as e:
            logger.error(f"❌ Initialization failed: {e}")

    def synthesize_script(self, script, output_path, gender="male"):
        if not self.model: return False
        
        audio_prompt = os.getenv(f"DEFAULT_VOICE_{gender.upper()}")
        chunks = self._prepare_chunks(script)
        audio_segments = []

        for i, chunk in enumerate(tqdm(chunks, desc="Synthesizing")):
            try:
                # Ensure we are passing the token if required by the API
                audio_tensor = self.model.generate(
                    text=chunk,
                    audio_prompt_path=audio_prompt if audio_prompt and os.path.exists(audio_prompt) else None
                )
                chunk_tmp = f"temp_{i}.wav"
                torchaudio.save(chunk_tmp, audio_tensor.cpu(), 24000)
                audio_segments.append(AudioSegment.from_wav(chunk_tmp))
                os.remove(chunk_tmp)
            except Exception as e:
                logger.warning(f"Chunk {i} failed, skipping: {e}")
        
        if audio_segments:
            final_audio = AudioSegment.empty()
            for seg in audio_segments:
                final_audio += seg + AudioSegment.silent(duration=400)
            final_audio.export(output_path, format="wav")
            return True
        return False

    def _prepare_chunks(self, text, max_words=150):
        text = text.replace("[PAUSE]", "...")
        words = text.split()
        return [" ".join(words[i:i + max_words]) for i in range(0, len(words), max_words)]
