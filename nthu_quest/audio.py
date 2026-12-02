"""Stream the bundled background music throughout campus and indoor scenes."""
from pathlib import Path
import sys

import pygame

<<<<<<< HEAD
BGM_PATH = Path(__file__).resolve().parents[1] / "assets" / "audio" / "nthu_8bit_bgm_v6.ogg"
BGM_VOLUME = 0.2


def start_background_music():
    """Start one continuous loop; audio failures must not prevent playing."""
=======
from .user_settings import DEFAULT_BGM_VOLUME_PERCENT, bgm_percent_to_gain, clamp_volume_percent

BGM_PATH = Path(__file__).resolve().parents[1] / "assets" / "audio" / "nthu_8bit_bgm_v6.ogg"
BGM_VOLUME = 0.2

_volume_percent = DEFAULT_BGM_VOLUME_PERCENT
_muted = False


def get_music_volume_percent():
    return _volume_percent


def is_music_muted():
    return _muted or _volume_percent == 0


def set_music_volume_percent(percent):
    """Apply a 0..100% BGM volume (80% == original 0.2 gain)."""
    global _volume_percent, _muted
    _volume_percent = clamp_volume_percent(percent)
    _muted = _volume_percent == 0
    if pygame.mixer.get_init() is not None:
        pygame.mixer.music.set_volume(bgm_percent_to_gain(_volume_percent))


def start_background_music(volume_percent=None):
    """Start one continuous loop; audio failures must not prevent playing."""
    global _volume_percent, _muted
    if volume_percent is not None:
        _volume_percent = clamp_volume_percent(volume_percent)
        _muted = _volume_percent == 0
>>>>>>> improvement
    if pygame.mixer.get_init() is None:
        print("無法播放背景音樂：音訊裝置未初始化。", file=sys.stderr)
        return False
    try:
        pygame.mixer.music.load(str(BGM_PATH))
<<<<<<< HEAD
        pygame.mixer.music.set_volume(BGM_VOLUME)
=======
        pygame.mixer.music.set_volume(0.0 if _muted else bgm_percent_to_gain(_volume_percent))
>>>>>>> improvement
        pygame.mixer.music.play(loops=-1, fade_ms=700)
    except (pygame.error, OSError) as error:
        print(f"無法播放背景音樂：{error}", file=sys.stderr)
        return False
    return True


def toggle_music_mute():
    """Mute without stopping the stream, so restoring sound keeps its place."""
<<<<<<< HEAD
    if pygame.mixer.get_init() is not None:
        volume = BGM_VOLUME if pygame.mixer.music.get_volume() == 0 else 0.0
        pygame.mixer.music.set_volume(volume)
=======
    global _muted, _volume_percent
    if pygame.mixer.get_init() is not None:
        if _muted or pygame.mixer.music.get_volume() == 0:
            _muted = False
            if _volume_percent == 0:
                _volume_percent = DEFAULT_BGM_VOLUME_PERCENT
            pygame.mixer.music.set_volume(bgm_percent_to_gain(_volume_percent))
        else:
            _muted = True
            pygame.mixer.music.set_volume(0.0)
>>>>>>> improvement
