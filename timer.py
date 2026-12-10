PRESETS = [15, 25, 45, 60]
BREAK_MINUTES = 5
MAX_SECONDS = 180 * 60


def format_duration(total_seconds: int) -> str:
    if total_seconds <= 0:
        return "0 phút"
    mins, secs = divmod(total_seconds, 60)
    if mins and secs:
        return f"{mins} phút {secs} giây"
    if mins:
        return f"{mins} phút"
    return f"{secs} giây"


class FocusTimer:
    def __init__(self, root, on_update, on_finish):
        self.root = root
        self.on_update = on_update
        self.on_finish = on_finish

        self.mode = "focus"
        self.state = "ready"
        self.duration_seconds = 25 * 60
        self.seconds_left = self.duration_seconds
        self.running = False
        self.timer_id = None
        self.sessions = 0
        self.total_seconds = 0

    def set_mode(self, mode: str, duration_seconds=None):
        self.mode = mode
        if duration_seconds is not None:
            self.duration_seconds = duration_seconds
        else:
            self.duration_seconds = (BREAK_MINUTES if mode == "break" else 25) * 60
        self.reset()

    def set_minutes(self, minutes: int):
        self.set_mode("focus", minutes * 60)

    def start(self):
        if not self.running:
            self.running = True
            self.state = "running"
            self.on_update()
            self.timer_id = self.root.after(1000, self._countdown)

    def pause(self):
        if not self.running:
            return
        self.running = False
        self.state = "paused"
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.on_update()

    def toggle_pause(self):
        if self.state == "running":
            self.pause()
        elif self.state == "paused":
            self.start()

    def reset(self):
        self.running = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.state = "ready"
        self.seconds_left = self.duration_seconds
        self.on_update()

    def _countdown(self):
        if not self.running:
            return
        self.seconds_left -= 1
        self.on_update()

        if self.seconds_left > 0:
            self.timer_id = self.root.after(1000, self._countdown)
        else:
            self.running = False
            self.timer_id = None
            if self.mode == "focus":
                self.sessions += 1
                self.total_seconds += self.duration_seconds
            self.on_finish()

    def format_time(self) -> str:
        mins, secs = divmod(self.seconds_left, 60)
        return f"{mins:02d}:{secs:02d}"

    def get_time_color(self) -> str:
        total = self.duration_seconds
        if self.seconds_left <= min(5 * 60, total * 0.2):
            return "#F87171"
        if self.seconds_left <= total / 3:
            return "#FACC15"
        return "#F8FAFC"
