"""Episode & Project Manifest State Manager."""
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

class ProjectManager:
    def __init__(self, project_dir: Path):
        self.project_dir = Path(project_dir)
        self.manifest_file = self.project_dir / "project.json"
        self._init_project()

    def _init_project(self):
        self.project_dir.mkdir(parents=True, exist_ok=True)
        if not self.manifest_file.exists():
            data = {
                "id": str(uuid.uuid4()),
                "title": "Untitled Episode",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "speakers": {},
                "stems": [],
                "target_lufs": -14.0
            }
            self.save_manifest(data)

    def load_manifest(self) -> dict:
        return json.loads(self.manifest_file.read_text(encoding="utf-8"))

    def save_manifest(self, data: dict):
        self.manifest_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def generate_srt_subtitles(self, turns: list, words_per_second: float = 2.5) -> str:
        """Generates standard SRT subtitle file from dialogue turns."""
        srt_lines = []
        current_time = 0.0

        for idx, turn in enumerate(turns, start=1):
            text = turn["text"]
            duration = max(1.5, len(text.split()) / words_per_second)
            start_str = self._format_timestamp(current_time)
            end_str = self._format_timestamp(current_time + duration)

            srt_lines.append(f"{idx}")
            srt_lines.append(f"{start_str} --> {end_str}")
            speaker_prefix = f"[{turn['speaker']}]: " if turn["speaker"] != "NARRATOR" else ""
            srt_lines.append(f"{speaker_prefix}{text}")
            srt_lines.append("")

            current_time += duration + 0.3  # Small pause between turns

        return "\n".join(srt_lines)

    @staticmethod
    def _format_timestamp(seconds: float) -> str:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds - int(seconds)) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
