import logging
import os
import re
from typing import Any

logger = logging.getLogger(__name__)

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError as exc:
    logger.warning("python-dotenv not installed; skipping .env load: %s", exc)

OpenAI: Any
try:
    from openai import OpenAI as _OpenAI

    OpenAI = _OpenAI
except ImportError:
    OpenAI = None

class StoryEngine:
    """
    Core engine for horror/mystery story generation.
    It utilizes NVIDIA's NIM (hosted Llama-3 / Nemotron models) to produce
    YouTube-optimized Reddit-style 'nosleep' content with high audience retention.
    """
    # 10 Core Story Video Types & Frameworks
    STORY_TYPES = {
        "personal_storytime": (
            "Personal Storytime: First-person account of an intense, scary, or pivotal life experience "
            "with intimate reactions and lessons learned."
        ),
        "reddit_internet": (
            "Reddit / Internet Stories (One-Shot): Full self-contained story starting and ending in one single episode (50+ min), "
            "featuring authentic internet caydence, high emotional stakes, and sequential [EDIT] updates."
        ),
        "horror_scary": (
            "Horror & Scary Stories (Multi-Series): Multi-part suspenseful narrative (Part 1, Part 2...) "
            "with chilling atmosphere, atmospheric dread, and cliffhanger transitions."
        ),
        "animated": (
            "Animated Story Script: Visual-friendly narrative with dynamic scene descriptions and punchy dialogue."
        ),
        "true_crime": (
            "True Crime & Mystery (Multi-Series): Investigative breakdown of unexplained cases, timelines, evidence, "
            "and trials structured in multi-part series."
        ),
        "history_bio": (
            "History & Biography (Multi-Series): Epic documentary narrative of historical turning points or figures."
        ),
        "documentary": (
            "Documentary / Mini-Doc (Multi-Series): In-depth investigative chapters with timeline reveals."
        ),
        "fiction_dramatized": (
            "Fiction / Dramatized Series (90+ min): Foolproof, multi-character immersive drama "
            "(Mafia, Werewolf/Alpha, Billionaire/Elite Betrayal, Mystery Thriller - NO Sci-Fi)."
        ),
        "mafia_werewolf": (
            "Mafia & Werewolf Fiction (90+ min): High-stakes elite betrayal, syndicate loyalty, or pack alpha dynamics "
            "spanning an epic foolproof narrative."
        ),
        "story_gameplay": (
            "Story-Based Gameplay: Immersive role-play survival or quest adventure."
        ),
        "commentary": (
            "Commentary with a Story: Analytical breakdown of dramatic internet events."
        ),
        # Legacy horror archetypes
        "mr_nightmare": "Grounded Realism / Stalker / Night Encounter (Mr. Nightmare style - Multi-Series)",
        "dark_somnium": "Atmospheric / Paranormal / Rules Horror (The Dark Somnium style - Multi-Series)",
        "creepypasta": "Classic Creepypasta / Cryptid / Urban Legend (Multi-Series)"
    }

    def __init__(self, api_key=None, model=None):
        """
        Connects to the NVIDIA NIM base URL.
        Requires a valid NVIDIA_API_KEY from the NIM dashboard.
        """
        self.api_key = api_key or os.getenv("NVIDIA_API_KEY")
        if not self.api_key:
            raise ValueError("[ERROR] No NVIDIA_API_KEY found. Check your .env file.")

        if OpenAI is None:
            raise ImportError("[ERROR] The 'openai' package is required for StoryEngine. Install it with 'pip install openai'.")

        self.model = model or os.getenv("NVIDIA_MODEL", "meta/llama-3.2-11b-vision-instruct")
        self.client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=self.api_key
        )

    @staticmethod
    def _resolve_target_range(duration_str, style: str) -> tuple[str, int, int]:
        """Resolve normalized duration label and target (min_words, max_words) range."""
        targets = {
            "50": (8500, 10000),
            "50+": (8500, 10500),
            "60": (9500, 11500),
            "90": (15000, 17500),
            "90+": (15000, 18000),
            "custom": (8500, 12000),
        }
        key = str(duration_str)
        if key in targets:
            min_w, max_w = targets[key]
            return key, min_w, max_w
        if style in ["fiction_dramatized", "mafia_werewolf"]:
            return "90+", 15000, 17500
        return "50+", 8500, 10000

    @staticmethod
    def _build_format_guideline(style: str) -> str:
        """Return format instructions tailored to the story archetype."""
        if style == "reddit_internet":
            return (
                "\nFORMAT REQUIREMENT — ONE-SHOT REDDIT STORY:\n"
                "- This must be a ONE-SHOT story starting and concluding completely within this single episode.\n"
                "- Follow an authentic Reddit confession / drama / personal dilemma caydence with [UPDATE] and [EDIT] sections.\n"
                "- Minimum duration: 50+ minutes (~8,500+ words). Complete beginning-to-end satisfaction.\n"
            )
        if style in ["fiction_dramatized", "mafia_werewolf"]:
            return (
                "\nFORMAT REQUIREMENT — FOOLPROOF FICTION (90+ MINUTES):\n"
                "- High-stakes, airtight narrative (Mafia, Werewolf / Alpha pack, Elite Betrayal, Mystery).\n"
                "- STRICT RULE: ABSOLUTELY NO SCI-FI MOVIES, ALIEN, CYBERPUNK, OR SCI-FI THEMES. "
                "Focus on raw human drama, power structures, loyalty, and betrayal.\n"
                "- Minimum duration: 90+ minutes (~15,000+ words).\n"
            )
        return (
            "\nFORMAT REQUIREMENT — MULTI-SERIES EPISODIC (IN SAME FILE):\n"
            "- Structure this as a MULTI-SERIES with distinct parts (e.g. PART 1: THE DISCOVERY, PART 2: THE CONFRONTATION).\n"
            "- Each part must deliver 50+ minutes of suspenseful, gripping narrative.\n"
            "- STRICT RULE: NO SCI-FI. Keep the narrative grounded in horror, true crime, history, or real-world suspense.\n"
        )

    def _build_story_prompt(
        self,
        topic: str,
        duration_label: str,
        min_words: int,
        max_words: int,
        style: str,
        multi_voice: bool = False,
        episode_context: str | None = None,
    ) -> str:
        """Assemble the retention-engineered storytelling prompt."""
        style_desc = self.STORY_TYPES.get(style, self.STORY_TYPES.get("reddit_internet"))
        format_guideline = self._build_format_guideline(style)
        dialogue_instructions = ""
        if multi_voice or style in ["fiction_dramatized", "mafia_werewolf"]:
            dialogue_instructions = (
                "\nMULTI-VOICE CHARACTER DIALOGUE FORMAT:\n"
                "- Tag spoken lines by character tag so the TTS engine can assign separate male and female actors:\n"
                "  [NARRATOR]: For scene narration and atmospheric descriptions.\n"
                "  [MALE_LEAD]: For the male protagonist or male speaking characters.\n"
                "  [FEMALE_LEAD]: For the female protagonist or female speaking characters.\n"
                "  [ANTAGONIST]: For villains, rival alphas, or treacherous figures.\n"
                "- Keep dialogue punchy, realistic, and emotionally reactive.\n"
            )
        context_prompt = ""
        if episode_context:
            context_prompt = (
                f"\nEPISODIC / MULTI-SERIES CONTEXT:\n"
                f"Previous Events / Lore Summary: {episode_context}\n"
                "- Open with a connection to previous events and escalate into the next chapter.\n"
            )
        return (
            "You are an elite YouTube storyteller and scriptwriter specializing in high-retention "
            "long-form audio narratives and podcasts.\n\n"
            f"Topic / Premise: {topic}\n"
            f"Story Framework: {style_desc}\n"
            f"Target Duration: {duration_label} minutes minimum ({min_words} to {max_words} words)\n\n"
            f"{format_guideline}\n{context_prompt}\n{dialogue_instructions}\n"
            "RETENTION-ENGINEERED NARRATIVE ARCHITECTURE (BASED ON YOUTUBE ALGORITHMIC METRICS):\n"
            "1. THE 30-SECOND COLD-OPEN HOOK: Open IN MEDIA RES with zero preamble and advertiser safety.\n"
            "2. THE SETUP & RELATIONAL GROUNDING (Minutes 1–3): Ground stakes before the facade collapses.\n"
            "3. NESTED NARRATIVE LOOPS (Every 8–10 Minutes): Open higher-stakes complications before resolving prior ones.\n"
            "4. MID-ROLL AD RETENTION ANCHORS (15%, 30%, 50%, 75%): Escalate immediately before break points.\n"
            "5. THE CLIMAX & COMPENSATORY JUSTICE: Decisive retribution; protagonist emerges victorious.\n\n"
            "STRICT CONSTRAINTS:\n"
            "- ABSOLUTELY NO SCI-FI, SPACE, CYBERPUNK, OR SCI-FI MOVIE ELEMENTS.\n"
            "- Integrate vocal nuances like [pause], [sigh], [whisper], [gasp] naturally at high-emotion moments.\n"
            "- Output ONLY the story script. Plain text narrative. No markdown meta-analysis or writer notes.\n"
            f"- Target word count: approximately {min_words} to {max_words} words.\n"
        )

    def _stream_story_completion(self, prompt: str, partial_path: str) -> str | None:
        """Stream completion chunks from NVIDIA NIM and persist partial checkpoints."""
        story_text = ""
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.85,
                top_p=0.95,
                max_tokens=16384,
                stream=True,
            )
            for chunk in completion:
                if not chunk.choices:
                    continue
                content = chunk.choices[0].delta.content
                if content is not None:
                    print(content, end="", flush=True)
                    story_text += content
                    if len(story_text) % 500 < 10:
                        with open(partial_path, "w", encoding="utf-8") as f:
                            f.write(story_text)

            if os.path.exists(partial_path):
                os.remove(partial_path)

            cleaned = re.sub(r"<think>.*?</think>", "", story_text, flags=re.DOTALL)
            cleaned = re.sub(r"^.*?</think>", "", cleaned, flags=re.DOTALL)
            return cleaned.strip()
        except Exception as e:
            print(f"\n[ERROR] NVIDIA NIM generation failed: {e}")
            if story_text:
                print(f"[INFO] Partial story saved to {partial_path}")
            return story_text or None

    def generate_story(self, topic, duration_str, style="horror_scary", multi_voice=False, episode_context=None):
        """Generate a long-form story script via NVIDIA NIM streaming."""
        if not topic or not str(topic).strip():
            raise ValueError("Story topic must be a non-empty string.")
        duration_label, min_words, max_words = self._resolve_target_range(duration_str, style)
        prompt = self._build_story_prompt(
            topic=topic,
            duration_label=duration_label,
            min_words=min_words,
            max_words=max_words,
            style=style,
            multi_voice=multi_voice,
            episode_context=episode_context,
        )
        print(f"\n[INFO] Contacting NVIDIA NIM ({self.model}) for a {duration_label}-min story...")
        safe_topic_slug = re.sub(r"[^\w-]", "_", topic[:20]).strip("_") or "narrative"
        partial_path = f"story_partial_{safe_topic_slug}.txt"
        return self._stream_story_completion(prompt, partial_path)
