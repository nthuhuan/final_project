"""Stream the bundled background music throughout campus and indoor scenes."""
from pathlib import Path
import sys

import pygame

from .user_settings import DEFAULT_BGM_VOLUME_PERCENT, bgm_percent_to_gain, clamp_volume_percent

BGM_PATH = Path(__file__).resolve().parents[1] / "assets" / "audio" / "nthu_8bit_bgm_v6.ogg"
SIDESTEP_SFX_PATH = Path(__file__).resolve().parents[1] / "assets" / "audio" / "shanshenbu.ogg"
BGM_VOLUME = 0.2
SIDESTEP_SFX_REFERENCE_GAIN = 0.75

_volume_percent = DEFAULT_BGM_VOLUME_PERCENT
_muted = False
_sidestep_sound = None
_sidestep_channel = None
_sidestep_failed = False


def get_music_volume_percent():
    return _volume_percent


def is_music_muted():
    return _muted or _volume_percent == 0


def _sidestep_gain():
    if is_music_muted():
        return 0.0
    return min(1.0, (_volume_percent / 80.0) * SIDESTEP_SFX_REFERENCE_GAIN)


def _sync_sidestep_volume():
    if pygame.mixer.get_init() is None:
        return
    if _sidestep_channel is not None:
        try:
            gain = _sidestep_gain()
            _sidestep_channel.set_volume(gain)
            if gain == 0.0:
                _sidestep_channel.stop()
        except pygame.error:
            pass


def set_music_volume_percent(percent):
    """Apply a 0..100% BGM volume (80% == original 0.2 gain)."""
    global _volume_percent, _muted
    _volume_percent = clamp_volume_percent(percent)
    _muted = _volume_percent == 0
    if pygame.mixer.get_init() is not None:
        pygame.mixer.music.set_volume(bgm_percent_to_gain(_volume_percent))
    _sync_sidestep_volume()


def start_background_music(volume_percent=None):
    """Start one continuous loop; audio failures must not prevent playing."""
    global _volume_percent, _muted
    if volume_percent is not None:
        _volume_percent = clamp_volume_percent(volume_percent)
        _muted = _volume_percent == 0
    if pygame.mixer.get_init() is None:
        print("無法播放背景音樂：音訊裝置未初始化。", file=sys.stderr)
        return False
    try:
        pygame.mixer.music.load(str(BGM_PATH))
        pygame.mixer.music.set_volume(0.0 if _muted else bgm_percent_to_gain(_volume_percent))
        pygame.mixer.music.play(loops=-1, fade_ms=700)
    except (pygame.error, OSError) as error:
        print(f"無法播放背景音樂：{error}", file=sys.stderr)
        return False
    return True


def play_sidestep_sfx():
    """Play the sidestep voice line on a dedicated channel, restarting on rapid presses."""
    global _sidestep_sound, _sidestep_channel, _sidestep_failed
    if is_music_muted() or pygame.mixer.get_init() is None:
        return False
    if _sidestep_sound is None:
        if _sidestep_failed:
            return False
        try:
            _sidestep_sound = pygame.mixer.Sound(str(SIDESTEP_SFX_PATH))
        except (pygame.error, OSError) as error:
            _sidestep_failed = True
            print(f"無法載入閃身步音效：{error}", file=sys.stderr)
            return False
    try:
        if _sidestep_channel is None:
            if pygame.mixer.get_num_channels() <= 0:
                return False
            _sidestep_channel = pygame.mixer.Channel(0)
        _sidestep_channel.stop()
        _sidestep_channel.set_volume(_sidestep_gain())
        _sidestep_channel.play(_sidestep_sound)
    except pygame.error as error:
        print(f"無法播放閃身步音效：{error}", file=sys.stderr)
        return False
    return True


def toggle_music_mute():
    """Mute without stopping the stream, so restoring sound keeps its place."""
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
    _sync_sidestep_volume()
