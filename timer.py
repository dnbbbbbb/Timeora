PRESETS = [15, 25, 45, 60]
BREAK_MINUTES = 5
MAX_HOURS = 23
MAX_SECONDS = MAX_HOURS * 3600 + 59 * 60 + 59


def format_duration(total_seconds: int) -> str:
    if total_seconds <= 0:
        return "0 phút"
    hours, rem = divmod(total_seconds, 3600)
    mins, secs = divmod(rem, 60)
    parts = []
    if hours:
        parts.append(f"{hours} giờ")
    if mins:
        parts.append(f"{mins} phút")
    if secs:
        parts.append(f"{secs} giây")
    return " ".join(parts)


class FocusTimer:
    def __init__(self, root, on_update, on_finish):
        self.root = root
        self.on_update = on_update
        self.on_finish = on_finish

        self.mode = "focus"
        self.state = "ready"
        self.duration_seconds = 25 * 60
        self.seconds_left = self.duration_seconds
        self.timer_id = None
        self.sessions = 0
        self.total_seconds = 0

    def _cancel_timer(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

    def set_mode(self, mode: str, duration_seconds=None):
        self.mode = mode
        default_sec = (BREAK_MINUTES if mode == "break" else 25) * 60
        self.duration_seconds = default_sec if duration_seconds is None else max(0, min(MAX_SECONDS, duration_seconds))
        self.reset()

    def set_minutes(self, minutes: int):
        self.set_mode("focus", minutes * 60)

    def set_duration(self, duration_seconds: int):
        if self.state != "ready":
            return
        self.duration_seconds = max(0, min(MAX_SECONDS, duration_seconds))
        self.seconds_left = self.duration_seconds
        self.on_update()

    def start(self):
        if self.state == "running" or self.seconds_left <= 0:
            return
        self.state = "running"
        self.on_update()
        self.timer_id = self.root.after(1000, self._countdown)

    def pause(self):
        if self.state != "running":
            return
        self._cancel_timer()
        self.state = "paused"
        self.on_update()

    def toggle_pause(self):
        if self.state == "running":
            self.pause()
        elif self.state == "paused":
            self.start()

    def toggle_play(self):
        if self.state == "ready":
            self.start()
        else:
            self.toggle_pause()

    def reset(self):
        self._cancel_timer()
        self.state = "ready"
        self.seconds_left = self.duration_seconds
        self.on_update()

    def _countdown(self):
        if self.state != "running":
            return
        self.seconds_left -= 1
        self.on_update()

        if self.seconds_left > 0:
            self.timer_id = self.root.after(1000, self._countdown)
            return

        self.timer_id = None
        if self.mode == "focus":
            self.sessions += 1
            self.total_seconds += self.duration_seconds
        self.on_finish()

    def get_hms(self) -> tuple[int, int, int]:
        hours, rem = divmod(self.seconds_left, 3600)
        mins, secs = divmod(rem, 60)
        return hours, mins, secs

    def format_time(self) -> str:
        hours, mins, secs = self.get_hms()
        return f"{hours:02d}:{mins:02d}:{secs:02d}"

    def get_time_color(self) -> str:
        if self.state == "ready" or self.duration_seconds <= 0:
            return "#F8FAFC"
        total = self.duration_seconds
        if self.seconds_left <= min(5 * 60, total * 0.2):
            return "#F87171"
        if self.seconds_left <= total / 3:
            return "#FACC15"
        return "#F8FAFC"
