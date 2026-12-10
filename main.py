"""main.py - Giao diện chính (Tkinter) của ứng dụng Timeora."""

import sys

sys.dont_write_bytecode = True  # Không tạo thư mục __pycache__ khi import module

import ctypes
import tkinter as tk
from tkinter import messagebox

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)  # Bật HiDPI giúp giao diện sắc nét
except Exception:
    pass

import sound
from timer import BREAK_MINUTES, PRESETS, FocusTimer

BG, FG, ACCENT, BTN = "#1E1E2E", "#F8FAFC", "#38BDF8", "#334155"
STATUS_STYLES = {
    "ready": ("● Sẵn sàng", "#94A3B8"),
    "running": ("▶ Đang chạy", "#22C55E"),
    "paused": ("⏸ Tạm dừng (Paused)", "#F59E0B"),
}


class TimeoraApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Timeora")
        self.root.configure(bg=BG, padx=28, pady=18)
        self.root.resizable(False, False)

        self.sound_enabled = tk.BooleanVar(value=True)
        self.topmost = tk.BooleanVar(value=False)
        self.timer = FocusTimer(root, on_update=self.update_display, on_finish=self.on_session_done)

        self.build_ui()
        self.update_mode_buttons()
        self.update_display()
        self.root.bind("<Key>", self.on_key)  # Phím tắt Space / R

    # ---------- 1. XÂY DỰNG GIAO DIỆN ----------
    def build_ui(self):
        tk.Label(self.root, text="TIMEORA", font=("Segoe UI", 20, "bold"), bg=BG, fg=ACCENT).pack(pady=(0, 8))

        # Chế độ Tập trung / Nghỉ ngắn (Pomodoro)
        mode_row = tk.Frame(self.root, bg=BG)
        mode_row.pack(pady=(0, 6))
        self.btn_focus = tk.Button(
            mode_row, text="Tập trung", width=11, font=("Segoe UI", 9, "bold"),
            relief="flat", pady=4, command=lambda: self.switch_mode("focus")
        )
        self.btn_focus.pack(side="left", padx=4)
        self.btn_break = tk.Button(
            mode_row, text=f"Nghỉ ngắn ({BREAK_MINUTES}p)", width=13, font=("Segoe UI", 9, "bold"),
            relief="flat", pady=4, command=lambda: self.switch_mode("break")
        )
        self.btn_break.pack(side="left", padx=4)

        # Đồng hồ đếm ngược & trạng thái (Đang chạy / Tạm dừng / Sẵn sàng)
        self.timer_label = tk.Label(self.root, text="25:00", font=("Consolas", 52, "bold"), bg=BG, fg=FG)
        self.timer_label.pack(pady=(6, 0))
        self.status_label = tk.Label(self.root, text="", font=("Segoe UI", 10, "bold"), bg=BG)
        self.status_label.pack(pady=(0, 8))

        # 4 mốc thời gian chọn nhanh
        preset_row = tk.Frame(self.root, bg=BG)
        preset_row.pack(pady=6)
        for m in PRESETS:
            tk.Button(
                preset_row, text=f"{m}p", width=5, font=("Segoe UI", 10, "bold"),
                bg=BTN, fg=FG, relief="flat", pady=4, command=lambda x=m: self.select_minutes(x)
            ).pack(side="left", padx=4)

        # Nhập thời gian tùy chỉnh
        custom_row = tk.Frame(self.root, bg=BG)
        custom_row.pack(pady=8)
        tk.Label(custom_row, text="Tùy chỉnh (phút):", font=("Segoe UI", 10), bg=BG, fg=FG).pack(side="left")
        self.custom_entry = tk.Entry(custom_row, width=6, font=("Segoe UI", 10), justify="center")
        self.custom_entry.pack(side="left", padx=6)
        self.custom_entry.bind("<Return>", lambda _: self.apply_custom())
        tk.Button(custom_row, text="Đặt", font=("Segoe UI", 10), bg=BTN, fg=FG, relief="flat", padx=10, command=self.apply_custom).pack(side="left")

        # 3 nút điều khiển: Start / Pause / Reset
        ctrl_row = tk.Frame(self.root, bg=BG)
        ctrl_row.pack(pady=12)
        for text, color, fg, cmd in (
            ("Bắt đầu", "#22C55E", "#052E16", self.timer.start),
            ("Tạm dừng", "#F59E0B", "#451A03", self.timer.pause),
            ("Đặt lại", "#EF4444", FG, self.timer.reset),
        ):
            tk.Button(
                ctrl_row, text=text, width=9, bg=color, fg=fg,
                font=("Segoe UI", 10, "bold"), relief="flat", pady=5, command=cmd
            ).pack(side="left", padx=4)

        # Bộ đếm số phiên hoàn thành
        self.session_label = tk.Label(self.root, text="Hoàn thành: 0 phiên (0 phút)", font=("Segoe UI", 10), bg=BG, fg="#CBD5E1")
        self.session_label.pack(pady=(4, 8))

        # Tùy chọn: Bật/tắt âm thanh & Ghim cửa sổ luôn trên cùng
        opt_row = tk.Frame(self.root, bg=BG)
        opt_row.pack()
        tk.Checkbutton(
            opt_row, text="Âm thanh", variable=self.sound_enabled, font=("Segoe UI", 9),
            bg=BG, fg="#CBD5E1", selectcolor=BTN, activebackground=BG, activeforeground=FG
        ).pack(side="left", padx=8)
        tk.Checkbutton(
            opt_row, text="Ghim cửa sổ", variable=self.topmost, font=("Segoe UI", 9),
            bg=BG, fg="#CBD5E1", selectcolor=BTN, activebackground=BG, activeforeground=FG,
            command=lambda: self.root.attributes("-topmost", self.topmost.get())
        ).pack(side="left", padx=8)

        tk.Label(self.root, text="Phím tắt: Space (Chạy/Dừng) • R (Đặt lại)", font=("Segoe UI", 8), bg=BG, fg="#94A3B8").pack(pady=(6, 0))

    # ---------- 2. XỬ LÝ TƯƠNG TÁC & CẬP NHẬT HIỂN THỊ ----------
    def switch_mode(self, mode: str):
        self.timer.set_mode(mode)
        self.update_mode_buttons()

    def select_minutes(self, minutes: int):
        self.timer.set_minutes(minutes)
        self.update_mode_buttons()

    def update_mode_buttons(self):
        is_focus = self.timer.mode == "focus"
        self.btn_focus.config(bg=ACCENT if is_focus else BTN, fg=BG if is_focus else FG)
        self.btn_break.config(bg=BTN if is_focus else "#22C55E", fg=FG if is_focus else "#052E16")

    def apply_custom(self):
        value = self.custom_entry.get().strip()
        if not value.isdigit() or not (1 <= int(value) <= 180):
            messagebox.showwarning("Lỗi", "Nhập số nguyên từ 1 đến 180 phút.")
            return
        self.select_minutes(int(value))
        self.custom_entry.delete(0, tk.END)
        self.root.focus()

    def on_key(self, event):
        """Phím tắt: Space để Start/Pause, R để Reset (bỏ qua khi đang gõ trong ô nhập)."""
        if isinstance(event.widget, tk.Entry):
            return
        if event.keysym == "space":
            self.timer.pause() if self.timer.running else self.timer.start()
        elif event.keysym.lower() == "r":
            self.timer.reset()

    def update_display(self):
        """Cập nhật số thời gian, màu sắc cảnh báo và trạng thái Chạy/Tạm dừng."""
        self.timer_label.config(text=self.timer.format_time(), fg=self.timer.get_time_color())
        text, color = STATUS_STYLES[self.timer.state]
        self.status_label.config(text=text, fg=color)

    def on_session_done(self):
        sound.play_done_sound(self.root, self.sound_enabled.get())
        if self.timer.mode == "focus":
            self.session_label.config(text=f"Hoàn thành: {self.timer.sessions} phiên ({self.timer.total_minutes} phút)")
            messagebox.showinfo("Hoàn thành!", f"Bạn đã hoàn thành phiên tập trung {self.timer.minutes} phút.")
        else:
            messagebox.showinfo("Hết giờ nghỉ!", "Sẵn sàng quay lại tập trung nhé.")
        self.timer.reset()


if __name__ == "__main__":
    root = tk.Tk()
    TimeoraApp(root)
    root.mainloop()
