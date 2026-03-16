import os
import torch
import torchaudio
import time
import sys
from pydub import AudioSegment
from tqdm import tqdm
from .utils import logger

# Enterprise-grade dependency check
try:
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    HAS_CHATTERBOX = True
except ImportError as e:
    import traceback
    logger.debug(f"Chatterbox import failed details: {e}")
    # Don't print full traceback unless in debug mode, but let's log it to a safe place
    HAS_CHATTERBOX = False
except Exception as e:
    logger.debug(f"Unexpected error during Chatterbox import: {e}")
    HAS_CHATTERBOX = False

class VoiceSynthesizer:
    def __init__(self):
        # Auto-detect best device for Enterprise scale
        self.device = os.getenv("DEVICE", "cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        
        if not HAS_CHATTERBOX:
            logger.warning("⚠️ Chatterbox-TTS (chatterbox-tts) not found in the current Python environment.")
            logger.warning(f"Python Path: {sys.executable}")
            return

        logger.info(f"🚀 Initializing Enterprise Narration Engine on {self.device}...")
        try:
            # The library internally uses os.getenv("HF_TOKEN")
            self.model = ChatterboxTurboTTS.from_pretrained(device=self.device)
            logger.info("✅ Chatterbox Turbo initialized successfully.")
        except Exception as e:
            logger.error(f"❌ Failed to load Chatterbox Engine: {e}")
            if "Token is required" in str(e):
                logger.warning("💡 TIP: This model requires a Hugging Face token. Ensure HF_TOKEN is in your .env")
            
            if self.device == "cuda":
                logger.info("Attempting CPU fallback...")
                try:
                    self.model = ChatterboxTurboTTS.from_pretrained(device="cpu")
                    self.device = "cpu"
                except:
                    pass

    def synthesize_script(self, script, output_path, gender="male"):
        """Enterprise-grade synthesis with chunking, stitching, and error recovery."""
        if not HAS_CHATTERBOX or not self.model:
            logger.error("❌ Synthesis aborted: Chatterbox library or model missing.")
            return False
            
        # Chatterbox Turbo requires audio_prompt_path OR pre-loaded conds.
        # Check environment for path to a reference wav
        audio_prompt = os.getenv(f"DEFAULT_VOICE_{gender.upper()}")
        
        # If no prompt provided, we can only hope the model has default conds loaded
        chunks = self._prepare_chunks(script)
        
        audio_segments = []
        pbar = tqdm(total=len(chunks), desc=f"🎙️ Synthesizing ({gender})", unit="chunk")
        
        for i, chunk in enumerate(chunks):
            try:
                # 3 retries per chunk for enterprise stability
                for attempt in range(3):
                    try:
                        # Fixed parameter name: audio_prompt_path
                        audio_tensor = self.model.generate(
                            text=chunk,
                            audio_prompt_path=audio_prompt if audio_prompt and os.path.exists(audio_prompt) else None,
                            temperature=0.8,
                            top_p=0.95
                        )
                        break
                    except Exception as inner_e:
                        if attempt == 2: raise inner_e
                        time.sleep(1)

                chunk_tmp = f"tmp_chunk_{i}_{int(time.time())}.wav"
                torchaudio.save(chunk_tmp, audio_tensor.cpu(), 24000)
                audio_segments.append(AudioSegment.from_wav(chunk_tmp))
                os.remove(chunk_tmp)
                
            except Exception as e:
                logger.error(f"⚠️ Chunk {i} failed: {e}. Inserting silence.")
                audio_segments.append(AudioSegment.silent(duration=500))
            finally:
                pbar.update(1)
        pbar.close()

        # Stitching
        if not audio_segments:
            return False

        print(f"🧵 Stitching {len(audio_segments)} segments...")
        final_audio = AudioSegment.empty()
        pause = AudioSegment.silent(duration=400) # Natural narrative pause
        
        for segment in audio_segments:
            final_audio += segment + pause
            
        try:
            final_audio.export(output_path, format="wav")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to export final audio: {e}")
            return False

    def _prepare_chunks(self, text, max_words=250):
        """Intelligent chunking that respects narrative structure."""
        text = text.replace("[PAUSE]", "...") 
        words = text.split()
        chunks, current = [], []
        
        for word in words:
            current.append(word)
            if len(current) >= max_words and word.endswith(('.', '!', '?', '...')):
                chunks.append(" ".join(current))
                current = []
        if current:
            chunks.append(" ".join(current))
            
        return chunks
