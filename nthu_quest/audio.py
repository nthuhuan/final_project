"""Stream the music and play short, independently retriggerable effects."""
from pathlib import Path
import sys

import pygame

from .user_settings import DEFAULT_BGM_VOLUME_PERCENT, bgm_percent_to_gain, clamp_volume_percent

AUDIO_DIR = Path(__file__).resolve().parents[1] / "assets" / "audio"
BGM_PATH = AUDIO_DIR / "nthu_adventure_v2.ogg"
SIDESTEP_SFX_PATH = AUDIO_DIR / "shanshenbu.ogg"
BGM_VOLUME = 0.2
SIDESTEP_SFX_REFERENCE_GAIN = 0.75
# Mixer channel, bundled sample, gain at the default volume setting.
_EFFECTS = {
    "sidestep": (0, SIDESTEP_SFX_PATH, SIDESTEP_SFX_REFERENCE_GAIN),
    "alarm": (1, AUDIO_DIR / "bookshop_alarm.wav", 0.30),
    "action": (2, AUDIO_DIR / "action.wav", 0.24),
    **{f"voice_{i}": (3, AUDIO_DIR / f"voice_{i}.wav", 0.14) for i in range(4)},
    "achievement": (4, AUDIO_DIR / "achievement.wav", 0.31),
    "message": (5, AUDIO_DIR / "phone_message.wav", 0.25),
    "payment": (6, AUDIO_DIR / "cash_register.wav", 0.37),
    "door": (7, AUDIO_DIR / "door_open.ogg", 0.53),
}

_volume_percent = DEFAULT_BGM_VOLUME_PERCENT
_muted = False
_sounds = {}


def get_music_volume_percent():
    return _volume_percent


def is_music_muted():
    return _muted or _volume_percent == 0


def _effect_gain(reference):
    if is_music_muted():
        return 0.0
    return min(1.0, (_volume_percent / DEFAULT_BGM_VOLUME_PERCENT) * reference)


def _sync_effect_volumes():
    if pygame.mixer.get_init() is None:
        return
    for index, _, reference in _EFFECTS.values():
        if index >= pygame.mixer.get_num_channels():
            continue
        channel = pygame.mixer.Channel(index)
        channel.set_volume(_effect_gain(reference))
        if is_music_muted():
            channel.stop()


def set_music_volume_percent(percent):
    """Apply a 0..100% BGM volume (80% == original 0.2 gain)."""
    global _volume_percent, _muted
    _volume_percent = clamp_volume_percent(percent)
    _muted = _volume_percent == 0
    if pygame.mixer.get_init() is not None:
        pygame.mixer.music.set_volume(bgm_percent_to_gain(_volume_percent))
    _sync_effect_volumes()


def start_background_music(volume_percent=None):
    """Start one continuous loop; audio failures must not prevent playing."""
    global _volume_percent, _muted
    _sounds.clear()  # A new game reinitializes the mixer.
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


def play_sfx(name):
    """Cache each sample on demand. One missing file cannot disable the others."""
    if is_music_muted() or pygame.mixer.get_init() is None:
        return False
    index, path, reference = _EFFECTS[name]
    if name not in _sounds:
        try:
            _sounds[name] = pygame.mixer.Sound(str(path))
        except (pygame.error, OSError) as error:
            _sounds[name] = None
            print(f"無法載入音效 {path.name}：{error}", file=sys.stderr)
    if _sounds[name] is None:
        return False
    try:
        if index >= pygame.mixer.get_num_channels():
            pygame.mixer.set_num_channels(1 + max(i for i, _, _ in _EFFECTS.values()))
        channel = pygame.mixer.Channel(index)
        channel.stop()
        channel.set_volume(_effect_gain(reference))
        channel.play(_sounds[name])
    except pygame.error as error:
        print(f"無法播放音效 {path.name}：{error}", file=sys.stderr)
        return False
    return True


def play_sidestep_sfx():
    return play_sfx("sidestep")


def play_click_sfx():
    """Use the same cue as Space for an activated phone control."""
    return play_sfx("action")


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
    _sync_effect_volumes()
