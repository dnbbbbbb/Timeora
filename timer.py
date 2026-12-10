"""timer.py - Logic đồng hồ: chọn thời gian, Start/Pause/Reset và đếm phiên."""

PRESETS = [15, 25, 45, 60]  # 4 mốc thời gian phổ biến (phút)


class FocusTimer:
    def __init__(self, root, on_tick, on_finish):
        self.root = root
        self.on_tick = on_tick
        self.on_finish = on_finish

        self.minutes = 25
        self.seconds_left = self.minutes * 60
        self.running = False
        self.timer_id = None
        self.sessions = 0
        self.total_minutes = 0

    def set_minutes(self, minutes: int):
        """Đặt thời lượng mới (phút) và reset đồng hồ."""
        self.minutes = minutes
        self.reset()

    def start(self):
        """Bắt đầu hoặc tiếp tục đếm ngược."""
        if not self.running:
            self.running = True
            self.timer_id = self.root.after(1000, self._countdown)

    def pause(self):
        """Tạm dừng đếm ngược."""
        self.running = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

    def reset(self):
        """Đưa đồng hồ về mốc thời gian đang chọn."""
        self.pause()
        self.seconds_left = self.minutes * 60
        self.on_tick(self.format_time())

    def _countdown(self):
        """Giảm 1 giây mỗi chu kỳ 1000ms và gọi on_finish khi về 0."""
        if not self.running:
            return
        self.seconds_left -= 1
        self.on_tick(self.format_time())

        if self.seconds_left > 0:
            self.timer_id = self.root.after(1000, self._countdown)
        else:
            self.running = False
            self.timer_id = None
            self.sessions += 1
            self.total_minutes += self.minutes
            self.on_finish()

    def format_time(self) -> str:
        """Định dạng thời gian còn lại thành chuỗi MM:SS."""
        mins, secs = divmod(self.seconds_left, 60)
        return f"{mins:02d}:{secs:02d}"
