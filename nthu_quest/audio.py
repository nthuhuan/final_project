"""Stream the music and play short, independently retriggerable effects."""
from array import array
from pathlib import Path
import sys

import pygame

from .settings import DEFAULT_SIDESTEP_START_MS
from .user_settings import DEFAULT_BGM_REFERENCE_GAIN, DEFAULT_BGM_VOLUME_PERCENT, clamp_volume_percent

AUDIO_DIR = Path(__file__).resolve().parents[1] / "assets" / "audio"
BGM_PATH = AUDIO_DIR / "nthu_adventure_v2.ogg"
SIDESTEP_SFX_PATH = AUDIO_DIR / "shanshenbu.ogg"
BGM_VOLUME = DEFAULT_BGM_REFERENCE_GAIN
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
    "wind": (8, AUDIO_DIR / "campus_wind.wav", 0.27),
    "plane": (9, AUDIO_DIR / "campus_jet.wav", 0.32),
    "buzz": (5, AUDIO_DIR / "phone_buzz.wav", 0.3),
    "switch": (2, AUDIO_DIR / "light_switch.wav", 0.22),
    "scooter_fall": (10, AUDIO_DIR / "scooter_fall.wav", 0.34),
}

DEFAULT_AUDIO_VOLUMES = {"bgm": BGM_VOLUME, **{name: gain for name, (_, _, gain) in _EFFECTS.items()}}
_volumes = DEFAULT_AUDIO_VOLUMES
_volume_percent = DEFAULT_BGM_VOLUME_PERCENT
_muted = False
_music_share = 1.0  # A quiet scene plays the music at a part of its volume.
_sounds = {}
_loop_levels = {}


def get_music_volume_percent():
    return _volume_percent


def is_music_muted():
    return _muted or _volume_percent == 0


def _gain(name):
    if is_music_muted():
        return 0.0
    return min(1.0, (_volume_percent / DEFAULT_BGM_VOLUME_PERCENT) * _volumes[name])


def _sync_music_volume():
    if pygame.mixer.get_init() is not None:
        pygame.mixer.music.set_volume(_gain("bgm") * _music_share)


def duck_music(share):
    """Lower the music for a quiet scene. 1 brings the usual volume back."""
    global _music_share
    if share != _music_share:
        _music_share = share
        _sync_music_volume()


def _sync_effect_volumes():
    if pygame.mixer.get_init() is None:
        return
    for name, (index, _, _) in _EFFECTS.items():
        if index >= pygame.mixer.get_num_channels():
            continue
        channel = pygame.mixer.Channel(index)
        # Four dialogue samples share a channel. Only rescale the one playing.
        current = channel.get_sound()
        if current is not None and current is not _sounds.get(name):
            continue
        if name in _loop_levels:
            gain, pan = _loop_levels[name]
            _set_loop_volume(channel, name, gain, pan)
        else:
            channel.set_volume(_gain(name))
        if is_music_muted():
            channel.stop()


def set_music_volume_percent(percent):
    """At 80% each sound plays at its configured reference level."""
    global _volume_percent, _muted
    _volume_percent = clamp_volume_percent(percent)
    _muted = _volume_percent == 0
    _sync_music_volume()
    _sync_effect_volumes()


def _sidestep_from(sound, start_ms):
    """Trim decoded mixer frames once, preserving the original Ogg file."""
    rate, bits, channels = pygame.mixer.get_init()
    skip = round(rate * start_ms / 1000)
    if skip == 0:
        return sound
    raw = sound.get_raw()[skip * channels * (abs(bits) // 8):]
    if not raw:
        return sound
    if bits == -16:
        # A short ramp prevents a click if the chosen offset cuts a waveform.
        samples = array("h", raw)
        frames = min(round(rate * .002), len(samples) // channels)
        for i in range(frames * channels):
            samples[i] = round(samples[i] * (i // channels) / frames)
        raw = samples.tobytes()
    return pygame.mixer.Sound(buffer=raw)


def start_background_music(volume_percent=None, *, volumes=None, sidestep_start_ms=DEFAULT_SIDESTEP_START_MS):
    """Start one continuous loop; audio failures must not prevent playing."""
    global _volume_percent, _muted, _volumes, _music_share
    _volumes = DEFAULT_AUDIO_VOLUMES if volumes is None else volumes
    _music_share = 1.0
    _sounds.clear()  # A new game reinitializes the mixer.
    _loop_levels.clear()
    if volume_percent is not None:
        _volume_percent = clamp_volume_percent(volume_percent)
        _muted = _volume_percent == 0
    if pygame.mixer.get_init() is None:
        print("無法播放背景音樂：音訊裝置未初始化。", file=sys.stderr)
        return False
    # Decode once per mixer session, outside the first sidestep frame.
    _load_sound("sidestep", start_ms=sidestep_start_ms)
    try:
        pygame.mixer.music.load(str(BGM_PATH))
        pygame.mixer.music.set_volume(_gain("bgm"))
        pygame.mixer.music.play(loops=-1, fade_ms=700)
    except (pygame.error, OSError) as error:
        print(f"無法播放背景音樂：{error}", file=sys.stderr)
        return False
    return True


def _load_sound(name, *, start_ms=0):
    _, path, _ = _EFFECTS[name]
    if name not in _sounds:
        try:
            sound = pygame.mixer.Sound(str(path))
            _sounds[name] = _sidestep_from(sound, start_ms) if name == "sidestep" else sound
        except (pygame.error, OSError) as error:
            _sounds[name] = None
            print(f"無法載入音效 {path.name}：{error}", file=sys.stderr)
    return _sounds[name]


def play_sfx(name):
    """Cache each sample on demand. One missing file cannot disable the others."""
    if not _gain(name) or pygame.mixer.get_init() is None:
        return False
    index, path, _ = _EFFECTS[name]
    sound = _load_sound(name)
    if sound is None:
        return False
    try:
        if index >= pygame.mixer.get_num_channels():
            pygame.mixer.set_num_channels(1 + max(i for i, _, _ in _EFFECTS.values()))
        channel = pygame.mixer.Channel(index)
        channel.stop()
        channel.set_volume(_gain(name))
        channel.play(sound)
    except pygame.error as error:
        print(f"無法播放音效 {path.name}：{error}", file=sys.stderr)
        return False
    return True


def _set_loop_volume(channel, name, gain, pan):
    volume = _gain(name) * gain
    channel.set_volume(volume * (1 - max(0, pan)), volume * (1 + min(0, pan)))


def stop_sfx(name):
    _loop_levels.pop(name, None)
    index = _EFFECTS[name][0]
    if pygame.mixer.get_init() is not None and index < pygame.mixer.get_num_channels():
        pygame.mixer.Channel(index).stop()


def loop_sfx(name, *, gain=1.0, pan=0.0):
    """Maintain a loop without restarting it; resume after F8 when audible again."""
    if not _gain(name) or pygame.mixer.get_init() is None or gain <= 0:
        stop_sfx(name)
        return False
    index = _EFFECTS[name][0]
    sound = _load_sound(name)
    if sound is None:
        return False
    try:
        if index >= pygame.mixer.get_num_channels():
            pygame.mixer.set_num_channels(1 + max(i for i, _, _ in _EFFECTS.values()))
        channel = pygame.mixer.Channel(index)
        gain, pan = max(0.0, min(1.0, gain)), max(-1.0, min(1.0, pan))
        _loop_levels[name] = (gain, pan)
        _set_loop_volume(channel, name, gain, pan)
        if not channel.get_busy() or channel.get_sound() is not sound:
            channel.play(sound, loops=-1)
    except pygame.error:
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
        if is_music_muted():
            _muted = False
            if _volume_percent == 0:
                _volume_percent = DEFAULT_BGM_VOLUME_PERCENT
            _sync_music_volume()
        else:
            _muted = True
            pygame.mixer.music.set_volume(0.0)
    _sync_effect_volumes()
