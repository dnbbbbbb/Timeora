"""sound.py - Phát âm thanh thông báo đa nền tảng (Windows / macOS / Linux)."""

import subprocess
import sys

try:
    import winsound
except ImportError:
    winsound = None


def play_done_sound(root, enabled: bool = True):
    """Phát chuông thông báo khi bật âm thanh (hỗ trợ cả Windows và macOS)."""
    if not enabled:
        return
    if winsound:
        winsound.Beep(1000, 500)
    elif sys.platform == "darwin":
        try:
            subprocess.Popen(["afplay", "/System/Library/Sounds/Glass.aiff"])
        except OSError:
            root.bell()
    else:
        root.bell()
