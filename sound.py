import subprocess
import sys

try:
    import winsound
except ImportError:
    winsound = None


def play_done_sound(root, enabled: bool = True):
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
