"""sound.py - Phát âm thanh thông báo khi hoàn thành phiên."""

try:
    import winsound
except ImportError:
    winsound = None


def play_done_sound(root, enabled: bool = True):
    """Phát tiếng chuông nếu đang bật âm thanh (Windows dùng winsound, HĐH khác dùng bell)."""
    if not enabled:
        return
    if winsound:
        winsound.Beep(1000, 500)
    else:
        root.bell()
