"""The size of the game window, shared by the language screen and the game itself."""
import sys

import pygame

DEFAULT_WINDOW_SIZE = (1200, 820)
MIN_WINDOW_SIZE = (640, 480)


def enable_windows_dpi_awareness():
    """Enable per-monitor DPI awareness on Windows before pygame creates a window."""
    if sys.platform != "win32":
        return False
    try:
        import ctypes
        user32 = getattr(ctypes, "windll", None)
        if user32 is None:
            return False
        try:
            # DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2 = -4
            if ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4)):
                return True
        except Exception:
            pass
        try:
            # PROCESS_PER_MONITOR_DPI_AWARE = 2
            if ctypes.windll.shcore.SetProcessDpiAwareness(2) == 0:
                return True
        except Exception:
            pass
        try:
            return bool(ctypes.windll.user32.SetProcessDPIAware())
        except Exception:
            return False
    except Exception:
        return False


def _windows_work_area():
    if sys.platform != "win32":
        return None
    try:
        import ctypes
        import ctypes.wintypes as wintypes
        rect = wintypes.RECT()
        if ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):
            width = rect.right - rect.left
            height = rect.bottom - rect.top
            if width > 0 and height > 0:
                return width, height
    except Exception:
        return None
    return None


def initial_window_size(preferred=DEFAULT_WINDOW_SIZE, *, work_area=None, desktop_size=None, ui_scale=1.0):
    """Choose an initial window size that fits inside the usable screen area."""
    pref_w, pref_h = preferred
    if work_area is None and desktop_size is None:
        if pygame.display.get_driver() == "dummy":
            return pref_w, pref_h
        work_area = _windows_work_area()
        if work_area is None:
            sizes = pygame.display.get_desktop_sizes()
            if sizes and sizes[0][0] > 0 and sizes[0][1] > 0:
                desktop_size = sizes[0]
            else:
                info = pygame.display.Info()
                if info.current_w > 0 and info.current_h > 0:
                    desktop_size = (info.current_w, info.current_h)
    scale = max(1.0, float(ui_scale))
    pref_w = round(pref_w * scale)
    pref_h = round(pref_h * scale)
    if work_area is not None:
        avail_w = max(320, int(work_area[0]) - 40)
        avail_h = max(240, int(work_area[1]) - 80)
    elif desktop_size is not None:
        avail_w = max(320, min(int(desktop_size[0]) - 60, round(desktop_size[0] * 0.92)))
        avail_h = max(240, min(int(desktop_size[1]) - 120, round(desktop_size[1] * 0.86)))
    else:
        return pref_w, pref_h
    return min(pref_w, avail_w), min(pref_h, avail_h)
