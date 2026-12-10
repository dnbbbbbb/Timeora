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
from timer import PRESETS, FocusTimer

BG, FG, ACCENT, BTN = "#1E1E2E", "#F8FAFC", "#38BDF8", "#334155"


class TimeoraApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Timeora")
        self.root.configure(bg=BG, padx=28, pady=20)
        self.root.resizable(False, False)

        self.timer = FocusTimer(root, on_tick=self.update_time, on_finish=self.on_session_done)
        self.build_ui()

    def build_ui(self):
        tk.Label(self.root, text="TIMEORA", font=("Segoe UI", 20, "bold"), bg=BG, fg=ACCENT).pack(pady=(0, 6))
        self.timer_label = tk.Label(self.root, text=self.timer.format_time(), font=("Consolas", 52, "bold"), bg=BG, fg=FG)
        self.timer_label.pack(pady=8)

        # 4 mốc thời gian chọn nhanh
        preset_row = tk.Frame(self.root, bg=BG)
        preset_row.pack(pady=8)
        for m in PRESETS:
            tk.Button(
                preset_row, text=f"{m}p", width=5, font=("Segoe UI", 10, "bold"),
                bg=BTN, fg=FG, relief="flat", pady=4, command=lambda x=m: self.timer.set_minutes(x)
            ).pack(side="left", padx=4)

        # Nhập thời gian tùy chỉnh
        custom_row = tk.Frame(self.root, bg=BG)
        custom_row.pack(pady=10)
        tk.Label(custom_row, text="Tùy chỉnh (phút):", font=("Segoe UI", 10), bg=BG, fg=FG).pack(side="left")
        self.custom_entry = tk.Entry(custom_row, width=6, font=("Segoe UI", 10), justify="center")
        self.custom_entry.pack(side="left", padx=6)
        self.custom_entry.bind("<Return>", lambda _: self.apply_custom())
        tk.Button(custom_row, text="Đặt", font=("Segoe UI", 10), bg=BTN, fg=FG, relief="flat", padx=10, command=self.apply_custom).pack(side="left")

        # Nút Start / Pause / Reset
        ctrl_row = tk.Frame(self.root, bg=BG)
        ctrl_row.pack(pady=14)
        for text, color, fg, cmd in (
            ("Bắt đầu", "#22C55E", "#052E16", self.timer.start),
            ("Tạm dừng", "#F59E0B", "#451A03", self.timer.pause),
            ("Đặt lại", "#EF4444", FG, self.timer.reset),
        ):
            tk.Button(
                ctrl_row, text=text, width=9, bg=color, fg=fg,
                font=("Segoe UI", 10, "bold"), relief="flat", pady=5, command=cmd
            ).pack(side="left", padx=4)

        # Hiển thị số phiên hoàn thành
        self.session_label = tk.Label(self.root, text="Hoàn thành: 0 phiên (0 phút)", font=("Segoe UI", 10), bg=BG, fg="#CBD5E1")
        self.session_label.pack(pady=(6, 0))

    def apply_custom(self):
        value = self.custom_entry.get().strip()
        if not value.isdigit() or not (1 <= int(value) <= 180):
            messagebox.showwarning("Lỗi", "Nhập số nguyên từ 1 đến 180 phút.")
            return
        self.timer.set_minutes(int(value))
        self.custom_entry.delete(0, tk.END)

    def update_time(self, text: str):
        self.timer_label.config(text=text)

    def on_session_done(self):
        self.session_label.config(text=f"Hoàn thành: {self.timer.sessions} phiên ({self.timer.total_minutes} phút)")
        sound.play_done_sound(self.root)
        messagebox.showinfo("Hoàn thành!", f"Bạn đã hoàn thành phiên {self.timer.minutes} phút.")
        self.timer.reset()


if __name__ == "__main__":
    root = tk.Tk()
    TimeoraApp(root)
    root.mainloop()
