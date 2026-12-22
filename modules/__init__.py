"""
Caydence Core Audio Drama & Storytelling Modules Package
"""
__version__ = "1.1.0"

from .audio_engine import AudioBuffer, AudioEngine, AudioMasteringConsole
from .cue_sheet import AudioDramaProducer, CueSheetParser
from .pipeline import (
    STORY_REGISTRY,
    TYPE_2_REGISTRY,
    AudioSynthesizer,
    PipelinedOrchestrator,
    ScriptwriterEngine,
    StoryCatalog,
    StoryType,
)
from .sound_design import SoundDesignEngine
from .spatial_mix import SpatialMixer
from .story_engine import StoryEngine
from .voice_engine import AgeFX, CharacterVoiceManager, FemaleVoiceBenchmark, VoiceEngine, VoiceProvider

__all__ = [
    "AudioEngine",
    "AudioBuffer",
    "AudioMasteringConsole",
    "StoryEngine",
    "VoiceEngine",
    "VoiceProvider",
    "CharacterVoiceManager",
    "AgeFX",
    "FemaleVoiceBenchmark",
    "SoundDesignEngine",
    "SpatialMixer",
    "CueSheetParser",
    "AudioDramaProducer",
    "StoryType",
    "StoryCatalog",
    "STORY_REGISTRY",
    "TYPE_2_REGISTRY",
    "ScriptwriterEngine",
    "AudioSynthesizer",
    "PipelinedOrchestrator",
]
