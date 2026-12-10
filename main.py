"""main.py - Ứng dụng đồng hồ tập trung Timeora (Tkinter)."""

import sys

sys.dont_write_bytecode = True  # Không tự sinh thư mục __pycache__

import tkinter as tk
from tkinter import messagebox

try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)  # Bật HiDPI giúp chữ & UI sắc nét trên Windows
except Exception:
    pass

try:
    import winsound
except ImportError:
    winsound = None

import statistics

PRESETS = [15, 25, 45, 60]  # 4 mốc thời gian phổ biến (phút)
BG, FG, ACCENT, BTN = "#1E1E2E", "#F8FAFC", "#38BDF8", "#334155"


class TimeoraApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Timeora")
        self.root.configure(bg=BG, padx=28, pady=20)
        self.root.resizable(False, False)

        # Trạng thái bộ đếm (lưu tạm trong RAM, không dùng CSDL)
        self.minutes = 25
        self.seconds_left = self.minutes * 60
        self.running = False
        self.timer_id = None
        self.history = []  # Lưu số phút của từng phiên đã hoàn thành

        self.build_ui()
        self.update_display()

    # ---------- 1. XÂY DỰNG GIAO DIỆN ----------
    def build_ui(self):
        tk.Label(self.root, text="TIMEORA", font=("Segoe UI", 20, "bold"), bg=BG, fg=ACCENT).pack(pady=(0, 6))

        self.timer_label = tk.Label(self.root, text="25:00", font=("Consolas", 52, "bold"), bg=BG, fg=FG)
        self.timer_label.pack(pady=8)

        # 4 nút chọn nhanh thời gian
        preset_frame = tk.Frame(self.root, bg=BG)
        preset_frame.pack(pady=8)
        for m in PRESETS:
            tk.Button(
                preset_frame, text=f"{m}p", width=5, font=("Segoe UI", 10, "bold"),
                bg=BTN, fg=FG, relief="flat", pady=4, command=lambda x=m: self.set_time(x)
            ).pack(side="left", padx=4)

        # Ô nhập thời gian tùy chỉnh
        custom_frame = tk.Frame(self.root, bg=BG)
        custom_frame.pack(pady=10)
        tk.Label(custom_frame, text="Tùy chỉnh (phút):", font=("Segoe UI", 10), bg=BG, fg=FG).pack(side="left")
        self.custom_entry = tk.Entry(custom_frame, width=6, font=("Segoe UI", 10), justify="center")
        self.custom_entry.pack(side="left", padx=6)
        self.custom_entry.bind("<Return>", lambda _: self.apply_custom())
        tk.Button(custom_frame, text="Đặt", font=("Segoe UI", 10), bg=BTN, fg=FG, relief="flat", padx=10, command=self.apply_custom).pack(side="left")

        # 3 nút điều khiển: Start / Pause / Reset
        ctrl_frame = tk.Frame(self.root, bg=BG)
        ctrl_frame.pack(pady=14)
        tk.Button(ctrl_frame, text="Bắt đầu", width=9, bg="#22C55E", fg="#052E16", font=("Segoe UI", 10, "bold"), relief="flat", pady=5, command=self.start).pack(side="left", padx=4)
        tk.Button(ctrl_frame, text="Tạm dừng", width=9, bg="#F59E0B", fg="#451A03", font=("Segoe UI", 10, "bold"), relief="flat", pady=5, command=self.pause).pack(side="left", padx=4)
        tk.Button(ctrl_frame, text="Đặt lại", width=9, bg="#EF4444", fg=FG, font=("Segoe UI", 10, "bold"), relief="flat", pady=5, command=self.reset).pack(side="left", padx=4)

        # Hiển thị số phiên hoàn thành & nút mở biểu đồ
        self.session_label = tk.Label(self.root, text="Hoàn thành: 0 phiên (0 phút)", bg=BG, fg="#CBD5E1", font=("Segoe UI", 10))
        self.session_label.pack(pady=(6, 12))

        tk.Button(
            self.root, text="Xem biểu đồ thống kê", bg=ACCENT, fg=BG,
            font=("Segoe UI", 10, "bold"), relief="flat", padx=14, pady=6,
            command=lambda: statistics.show_chart(self.root, self.history)
        ).pack()

    # ---------- 2. TÙY CHỈNH THỜI GIAN ----------
    def set_time(self, minutes: int):
        self.minutes = minutes
        self.reset()

    def apply_custom(self):
        value = self.custom_entry.get().strip()
        if not value.isdigit() or not (1 <= int(value) <= 180):
            messagebox.showwarning("Lỗi", "Nhập số nguyên từ 1 đến 180 phút.")
            return
        self.set_time(int(value))
        self.custom_entry.delete(0, tk.END)

    # ---------- 3. ĐIỀU KHIỂN ĐỒNG HỒ ----------
    def start(self):
        if not self.running:
            self.running = True
            self.timer_id = self.root.after(1000, self.countdown)

    def pause(self):
        self.running = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

    def reset(self):
        self.pause()
        self.seconds_left = self.minutes * 60
        self.update_display()

    def countdown(self):
        if not self.running:
            return
        self.seconds_left -= 1
        self.update_display()
        if self.seconds_left > 0:
            self.timer_id = self.root.after(1000, self.countdown)
        else:
            self.complete_session()

    def update_display(self):
        mins, secs = divmod(self.seconds_left, 60)
        self.timer_label.config(text=f"{mins:02d}:{secs:02d}")

    # ---------- 4. HOÀN THÀNH PHIÊN & ÂM THANH ----------
    def complete_session(self):
        self.running = False
        self.timer_id = None
        self.history.append(self.minutes)
        self.session_label.config(text=f"Hoàn thành: {len(self.history)} phiên ({sum(self.history)} phút)")
        self.play_sound()
        messagebox.showinfo("Hoàn thành!", f"Bạn đã hoàn thành phiên {self.minutes} phút.")
        self.reset()

    def play_sound(self):
        if winsound:
            winsound.Beep(1000, 500)
        else:
            self.root.bell()


if __name__ == "__main__":
    root = tk.Tk()
    TimeoraApp(root)
    root.mainloop()
