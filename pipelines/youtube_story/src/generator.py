import os
import time
import json
import re
import sys
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

try:
    from tqdm import tqdm
except ImportError:
    def tqdm(iterable, *args, **kwargs):
        return iterable

from .utils import logger
from .config import NEMOTRON_SYSTEM_KNOWLEDGE

DURATION_TO_WORDS = {
    10: 1500,
    15: 2250,
    20: 3000,
    25: 3750,
    30: 4500,
}

# Combine base prompt with the specific Chatterbox knowledge
SYSTEM_PROMPT = f"{NEMOTRON_SYSTEM_KNOWLEDGE}\n\n[CORE DIRECTIVE]: Write in a professional narration style with high emotional stakes."

class ScriptGenerator:
    def __init__(self):
        self.api_key = os.getenv("NVIDIA_API_KEY")
        self.model = os.getenv("NEMOTRON_MODEL", "nvidia/nemotron-3-super-120b-a12b")
        if not self.api_key or not OpenAI:
            logger.warning("NVIDIA_API_KEY or openai package not found. Generator will be in mock mode.")
        if OpenAI and self.api_key and self.api_key != "mock":
            self.client = OpenAI(
                base_url="https://integrate.api.nvidia.com/v1",
                api_key=self.api_key
            )
        else:
            self.client = None

    def generate_script(self, title, idea_or_text, duration_min=30, is_source_text=False):
        target_words = DURATION_TO_WORDS.get(duration_min, 4500)
        logger.info(f"Generating {duration_min}-min script (~{target_words} words) for '{title}'...")
        
        if not self.api_key or self.api_key == "mock":
            logger.info("NVIDIA_API_KEY is not configured; generating structured offline draft.")
            return (
                f"[NARRATION SCRIPT: {title}]\n\n"
                f"They told us never to explore the lower chambers [sigh]. But curiosity is a persistent trap.\n"
                f"[PAUSE] Every sound in the corridor echoed like a distant warning.\n"
                f"Estimated target wordcount: {target_words} words for {duration_min} minutes.\n"
                f"Source premise: {idea_or_text[:100]}...\n"
                f"[gasp] And then, the door clicked shut from the outside."
            )

        if duration_min >= 20:
            return self._generate_script_in_parts(title, idea_or_text, target_words, is_source_text)
            
        prompt = f"""Write a YouTube narration script for '{title}'.
        Target length: {target_words} words.
        {'Source text' if is_source_text else 'Base idea'}: {idea_or_text[:8000]}
        
        Requirements:
        1. Gripping hook.
        2. Escalating tension.
        3. Professional pacing (at least {target_words} words).
        4. Cinematic language and strategic use of [laugh], [sigh], [gasp], and [PAUSE] markers.
        """

        return self._sanitize_text(self._stream_generation(prompt))

    def _stream_generation(self, prompt, system_prompt=SYSTEM_PROMPT, max_tokens=8192):
        logger.info("Starting stream...")
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=1,
                top_p=0.95,
                max_tokens=max_tokens,
                extra_body={"chat_template_kwargs": {"enable_thinking": True}, "reasoning_budget": 16384},
                stream=True
            )

            full_content = ""
            for chunk in completion:
                if not chunk.choices: continue
                delta = chunk.choices[0].delta
                
                # Capture reasoning (thinking)
                reasoning = getattr(delta, "reasoning_content", None)
                if reasoning:
                    sanitized_reasoning = self._sanitize_text(reasoning)
                    sys.stdout.write(f"\033[90m{sanitized_reasoning}\033[0m") # Gray for thinking
                    sys.stdout.flush()
                
                # Capture actual content
                if delta.content:
                    sanitized_content = self._sanitize_text(delta.content)
                    full_content += sanitized_content
                    sys.stdout.write(sanitized_content)
                    sys.stdout.flush()
            
            print("\n")
            return full_content
        except Exception as e:
            logger.error(f"Stream generation failed: {e}")
            raise RuntimeError(f"Stream generation failed: {e}") from e

    def _generate_script_in_parts(self, title, idea_or_text, target_words, is_source_text):
        sections = [
            ("Hook / Setup", f"the first 1/3 of the story (~{target_words//3} words). Focus on the setup and the atmospheric hook."),
            ("Build-up", f"the middle 1/3 of the story (~{target_words//3} words). Escalate the tension and mystery."),
            ("Climax / Outro", f"the final 1/3 of the story (~{target_words//3} words). Deliver a terrifying climax and a haunting final line.")
        ]
        
        combined_script = ""
        # Progress bar for sections
        for name, goal in tqdm(sections, desc="Generating Story Sections", unit="part"):
            logger.info(f"\n--- Section: {name} ---")
            context = f"Previous part: {combined_script[-1500:]}" if combined_script else f"{'Source story' if is_source_text else 'Idea'}: {idea_or_text[:4000]}"
            prompt = f"Write the {goal} for the story '{title}'. {context}\nEnsure consistent tone with previous parts."
            
            part_text = self._stream_generation(prompt, max_tokens=4096)
            combined_script += "\n\n" + self._sanitize_text(part_text)
                
        return combined_script.strip()

    def _sanitize_text(self, text):
        """Cleans up Nemotron artifacts and encoding oddities."""
        # Fix common latin-1 to utf-8 misinterpretations
        replacements = {
            "â€”": "—",
            "â€“": "–",
            "â€™": "'",
            "â€œ": '"',
            "â€\x9d": '"',
            "â€¦": "...",
            "\u2013": "-",
            "\u2014": "-",
            "\u2018": "'",
            "\u2019": "'",
            "\u201c": '"',
            "\u201d": '"'
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
        return text

    def generate_metadata(self, script):
        logger.info("Generating SEO metadata...")
        prompt = f"Based on this script, generate a JSON with 'description' (4000 chars), 'tags' (30 items), and 'thumbnail_prompt':\n\n{script[:2000]}"
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2048
            )
            raw = completion.choices[0].message.content
            if not raw:
                return self._get_default_metadata()
            
            # Clean md blocks
            raw_clean = re.sub(r'```json\s*|\s*```', '', raw).strip()
            start = raw_clean.find("{")
            end = raw_clean.rfind("}") + 1
            if start == -1 or end == 0:
                return self._get_default_metadata()
                
            return json.loads(raw_clean[start:end])
        except Exception as e:
            logger.error(f"Metadata generation failed: {e}")
            return self._get_default_metadata()

    def _get_default_metadata(self):
        return {
            "description": "Watch the latest story! #horror #narration #mystery",
            "tags": ["scary stories", "narration", "horror", "mystery"],
            "thumbnail_prompt": "Dark, cinematic, dramatic lighting, high quality horror aesthetic"
        }
