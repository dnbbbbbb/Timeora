"""timer.py - Logic đồng hồ: Focus/Break, đổi màu theo thời gian, trạng thái và đếm phiên."""

PRESETS = [15, 25, 45, 60]  # 4 mốc tập trung phổ biến (phút)
BREAK_MINUTES = 5           # Thời lượng nghỉ ngắn mặc định (phút)


class FocusTimer:
    def __init__(self, root, on_update, on_finish):
        self.root = root
        self.on_update = on_update
        self.on_finish = on_finish

        self.mode = "focus"   # "focus" (tập trung) hoặc "break" (nghỉ ngắn)
        self.state = "ready"  # "ready" | "running" | "paused"
        self.minutes = 25
        self.seconds_left = self.minutes * 60
        self.running = False
        self.timer_id = None
        self.sessions = 0
        self.total_minutes = 0

    def set_mode(self, mode: str, minutes=None):
        """Chuyển chế độ Tập trung / Nghỉ ngắn và đặt thời lượng tương ứng."""
        self.mode = mode
        self.minutes = minutes if minutes is not None else (BREAK_MINUTES if mode == "break" else 25)
        self.reset()

    def set_minutes(self, minutes: int):
        """Đặt thời lượng tập trung (phút) và reset đồng hồ."""
        self.set_mode("focus", minutes)

    def start(self):
        """Bắt đầu hoặc tiếp tục đếm ngược."""
        if not self.running:
            self.running = True
            self.state = "running"
            self.on_update()
            self.timer_id = self.root.after(1000, self._countdown)

    def pause(self):
        """Tạm dừng đếm ngược (chỉ chuyển sang Paused nếu đang chạy)."""
        if not self.running:
            return
        self.running = False
        self.state = "paused"
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.on_update()

    def toggle_pause(self):
        """Tạm dừng khi đang chạy, hoặc hủy dừng để chạy tiếp khi đang tạm dừng."""
        if self.state == "running":
            self.pause()
        elif self.state == "paused":
            self.start()

    def reset(self):
        """Đưa đồng hồ về trạng thái sẵn sàng ở mốc thời gian đang chọn."""
        self.running = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.state = "ready"
        self.seconds_left = self.minutes * 60
        self.on_update()

    def _countdown(self):
        """Giảm 1 giây mỗi chu kỳ 1000ms; chỉ cộng phiên khi hoàn thành chế độ Tập trung."""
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
                self.total_minutes += self.minutes
            self.on_finish()

    def format_time(self) -> str:
        """Định dạng thời gian còn lại thành chuỗi MM:SS."""
        mins, secs = divmod(self.seconds_left, 60)
        return f"{mins:02d}:{secs:02d}"

    def get_time_color(self) -> str:
        """Đổi màu đồng hồ: trắng (còn nhiều) -> vàng (<= 1/3) -> đỏ dịu (<= 5p hoặc <= 20%)."""
        total = self.minutes * 60
        if self.seconds_left <= min(5 * 60, total * 0.2):
            return "#F87171"  # Đỏ san hô dễ nhìn
        if self.seconds_left <= total / 3:
            return "#FACC15"  # Vàng sáng
        return "#F8FAFC"      # Trắng
