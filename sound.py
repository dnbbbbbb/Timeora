"""sound.py - Phát âm thanh thông báo khi hoàn thành phiên."""

try:
    import winsound
except ImportError:
    winsound = None


def play_done_sound(root):
    """Phát tiếng chuông thông báo (Windows dùng winsound, HĐH khác dùng bell)."""
    if winsound:
        winsound.Beep(1000, 500)
    else:
        root.bell()
