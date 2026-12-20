"""Automated Test Suite for Wisper YouTube Story Pipeline.

Validates ProjectManager directory orchestration, metadata persistence,
slug sanitization, duration-to-wordcount mapping, and script generator offline mode.
"""

import os
import shutil
import tempfile
import unittest

from src.manager import ProjectManager
from src.utils import slugify, save_json, load_json
from src.generator import DURATION_TO_WORDS, ScriptGenerator


class TestWisperPipeline(unittest.TestCase):
    """Tests the Wisper project management and scripting pipeline."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="wisper_test_")
        self.pm = ProjectManager(projects_root=self.temp_dir)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_project_creation_and_metadata(self):
        """Ensure projects are assigned sequential IDs and structured metadata."""
        path1, meta1 = self.pm.create_project("The Forgotten Bunker", "https://reddit.com/r/nosleep/1")
        self.assertEqual(meta1["id"], 1)
        self.assertEqual(meta1["title"], "The Forgotten Bunker")
        self.assertEqual(meta1["status"], "discovered")
        self.assertTrue(os.path.isdir(path1))

        path2, meta2 = self.pm.create_project("Midnight Transmission", "https://reddit.com/r/nosleep/2")
        self.assertEqual(meta2["id"], 2)

        # Verify listing
        projects = self.pm.list_projects()
        self.assertEqual(len(projects), 2)
        self.assertEqual(projects[0]["id"], 1)
        self.assertEqual(projects[1]["id"], 2)

    def test_metadata_update(self):
        """Ensure metadata can be updated with script and audio milestones."""
        path, meta = self.pm.create_project("Echoes in the Static", "http://example.com")
        self.assertEqual(meta["status"], "discovered")

        updated = self.pm.update_metadata(path, {"status": "script_generated", "word_count": 4520})
        self.assertEqual(updated["status"], "script_generated")
        self.assertEqual(updated["word_count"], 4520)

        # Verify disk persistence
        reloaded = self.pm.get_project_metadata(path)
        self.assertEqual(reloaded["status"], "script_generated")

    def test_slugify_sanitization(self):
        """Verify special characters, emojis, and spaces are slugified cleanly."""
        title = "My Friend's Camera Found in the Woods (Pt. 2) [UPDATE!]"
        slug = slugify(title)
        self.assertNotIn("?", slug)
        self.assertNotIn("[", slug)
        self.assertNotIn("]", slug)
        self.assertNotIn("'", slug)
        self.assertNotIn("(", slug)
        self.assertNotIn(")", slug)
        self.assertIn("woods", slug)
        self.assertIn("pt_2", slug)

    def test_duration_to_words_mapping(self):
        """Verify pacing ratios for YouTube storytelling."""
        self.assertEqual(DURATION_TO_WORDS[10], 1500)
        self.assertEqual(DURATION_TO_WORDS[15], 2250)
        self.assertEqual(DURATION_TO_WORDS[20], 3000)
        self.assertEqual(DURATION_TO_WORDS[30], 4500)

    def test_script_generator_offline_mock(self):
        """Verify ScriptGenerator generates structured draft when offline."""
        os.environ["NVIDIA_API_KEY"] = "mock"
        gen = ScriptGenerator()
        script = gen.generate_script(
            title="The Silent Station",
            idea_or_text="An abandoned radio tower in northern Montana begins broadcasting coordinates.",
            duration_min=15,
        )
        self.assertIn("The Silent Station", script)
        self.assertIn("[sigh]", script)
        self.assertIn("[gasp]", script)


if __name__ == "__main__":
    unittest.main()
