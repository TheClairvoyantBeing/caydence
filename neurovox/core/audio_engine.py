"""Mastering Engine: Equal-Power Crossfading, Ambient Ducking & EBU R128 Normalization."""
import math

class AudioStitcher:
    """Calculates smooth equal-power crossfade curves to prevent boundary click artifacts."""
    @staticmethod
    def calculate_equal_power_gains(crossfade_samples: int) -> list:
        """Returns (fade_out, fade_in) gain multipliers using constant power curves."""
        gains = []
        for i in range(crossfade_samples):
            fraction = i / float(crossfade_samples)
            fade_out = math.cos(fraction * (math.pi / 2.0))
            fade_in = math.sin(fraction * (math.pi / 2.0))
            gains.append((fade_out, fade_in))
        return gains

class AudioDucker:
    """Dynamic background music ducking engine."""
    def __init__(self, ducking_db: float = -18.0, ramp_ms: int = 350):
        self.ducking_db = ducking_db
        self.ramp_ms = ramp_ms

    def get_ducked_gain(self, is_voice_active: bool) -> float:
        """Converts dB attenuation to linear amplitude multiplier."""
        if is_voice_active:
            # 10^(dB/20) -> -18 dB ≈ 0.1259 linear multiplier
            return round(10.0 ** (self.ducking_db / 20.0), 4)
        return 1.0

class LoudnessMaster:
    """EBU R128 Loudness Target Compliance (-14 LUFS for YouTube & Podcasts)."""
    TARGET_LUFS = -14.0
    TRUE_PEAK_LIMIT_DBTP = -1.0

    @classmethod
    def calculate_normalization_gain(cls, integrated_lufs: float) -> float:
        """Returns gain adjustment needed to hit exactly -14 LUFS."""
        gain_db = cls.TARGET_LUFS - integrated_lufs
        return round(gain_db, 2)
