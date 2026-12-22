"""
Caydence Industrial Long-Form Audio Pipeline Package.
Provides end-to-end 50+ min multi-chapter story generation and pipelined neural voice synthesis.
"""

from .catalog import STORY_REGISTRY, TYPE_2_REGISTRY, TYPE_3_REGISTRY, StoryCatalog, StoryType
from .orchestrator import PipelinedOrchestrator
from .scriptwriter import ScriptwriterEngine
from .synthesizer import AudioSynthesizer

__all__ = [
    "StoryType",
    "StoryCatalog",
    "STORY_REGISTRY",
    "TYPE_2_REGISTRY",
    "TYPE_3_REGISTRY",
    "ScriptwriterEngine",
    "AudioSynthesizer",
    "PipelinedOrchestrator",
]
