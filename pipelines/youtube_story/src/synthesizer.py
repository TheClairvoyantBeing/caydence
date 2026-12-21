import os
import tempfile
import torch
import torchaudio
from pydub import AudioSegment
from tqdm import tqdm
from .utils import logger

try:
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    HAS_CHATTERBOX = True
except ImportError:
    HAS_CHATTERBOX = False


class VoiceSynthesizer:
    def __init__(self, sample_rate=24000):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.sample_rate = sample_rate
        self.model = None

        if not HAS_CHATTERBOX:
            logger.error("Chatterbox-TTS not installed.")
            return

        try:
            # The library internally reads os.getenv("HF_TOKEN") inside from_pretrained
            self.model = ChatterboxTurboTTS.from_pretrained(device=self.device)
            logger.info(f"Chatterbox loaded on {self.device}")
        except Exception as e:
            logger.error(f"Initialization failed: {e}")

    def synthesize_script(self, script, output_path, gender="male"):
        if not self.model:
            return False

        audio_prompt = os.getenv(f"DEFAULT_VOICE_{gender.upper()}")
        chunks = self._prepare_chunks(script)
        audio_segments = []
        failed_chunks = 0

        for i, chunk in enumerate(tqdm(chunks, desc="Synthesizing")):
            tmp_path = None
            try:
                audio_tensor = self.model.generate(
                    text=chunk,
                    audio_prompt_path=audio_prompt if audio_prompt and os.path.exists(audio_prompt) else None
                )
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                    tmp_path = tmp_file.name
                torchaudio.save(tmp_path, audio_tensor.cpu(), self.sample_rate)
                audio_segments.append(AudioSegment.from_wav(tmp_path))
            except Exception as e:
                failed_chunks += 1
                logger.error(f"Chunk {i} failed: {e}")
            finally:
                if tmp_path and os.path.exists(tmp_path):
                    try:
                        os.remove(tmp_path)
                    except OSError as exc:
                        logger.warning(f"Failed to remove temp audio file {tmp_path}: {exc}")

        if failed_chunks:
            logger.warning(f"{failed_chunks}/{len(chunks)} chunk(s) failed during synthesis.")
            return False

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
