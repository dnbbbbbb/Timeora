import winsound


def play_done_sound(enabled: bool = True):
    if enabled:
        winsound.Beep(1000, 500)
