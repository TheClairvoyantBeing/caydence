"""Script Parser with Multi-Speaker Dialogue and Emotion Cue Extraction."""
import re

class ScriptParser:
    @staticmethod
    def parse_script(script_text: str) -> list:
        """
        Parses structured scripts into character turns with extracted emotion cues.
        Example turn:
        NARRATOR: [whispers] The cellar door was open.
        """
        turns = []
        lines = script_text.strip().split("\n")

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Match SPEAKER: [emotion] Text
            m = re.match(r'^([A-Z0-9\s_-]+):\s*(?:\[(.*?)\])?\s*(.*)$', line)
            if m:
                speaker = m.group(1).strip()
                emotion = (m.group(2) or "neutral").strip()
                text = m.group(3).strip()
                turns.append({
                    "speaker": speaker,
                    "emotion": emotion,
                    "text": text
                })
            else:
                # Default to narrator turn
                turns.append({
                    "speaker": "NARRATOR",
                    "emotion": "neutral",
                    "text": line
                })

        return turns
