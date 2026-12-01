"""Stream the bundled background music throughout campus and indoor scenes."""
from pathlib import Path
import sys

import pygame

BGM_PATH = Path(__file__).resolve().parents[1] / "assets" / "audio" / "nthu_8bit_bgm_v6.ogg"
BGM_VOLUME = 0.2


def start_background_music():
    """Start one continuous loop; audio failures must not prevent playing."""
    if pygame.mixer.get_init() is None:
        print("無法播放背景音樂：音訊裝置未初始化。", file=sys.stderr)
        return False
    try:
        pygame.mixer.music.load(str(BGM_PATH))
        pygame.mixer.music.set_volume(BGM_VOLUME)
        pygame.mixer.music.play(loops=-1, fade_ms=700)
    except (pygame.error, OSError) as error:
        print(f"無法播放背景音樂：{error}", file=sys.stderr)
        return False
    return True


def toggle_music_mute():
    """Mute without stopping the stream, so restoring sound keeps its place."""
    if pygame.mixer.get_init() is not None:
        volume = BGM_VOLUME if pygame.mixer.music.get_volume() == 0 else 0.0
        pygame.mixer.music.set_volume(volume)
