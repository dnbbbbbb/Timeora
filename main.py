import sys

sys.dont_write_bytecode = True

import ctypes
import tkinter as tk
import webbrowser
from tkinter import messagebox

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

import sound
from timer import BREAK_MINUTES, MAX_SECONDS, PRESETS, FocusTimer, format_duration

IS_MAC = sys.platform == "darwin"
FONT = "Helvetica" if IS_MAC else "Segoe UI"
MONO = "Menlo" if IS_MAC else "Consolas"
BG, FG, ACCENT, BTN = "#1E1E2E", "#F8FAFC", "#38BDF8", "#334155"
DISABLED_BG, DISABLED_FG = "#262637", "#64748B"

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
        self.preset_buttons = []
        self.timer = FocusTimer(root, on_update=self.update_display, on_finish=self.on_session_done)

        self.build_ui()
        self.update_display()
        self.root.bind("<Key>", self.on_key)

    def make_button(self, parent, text, bg, fg, cmd, **kw):
        # macOS buttons don't tint bg reliably, use highlightbackground instead
        opts = {"highlightbackground": BG, "fg": "#0F172A"} if IS_MAC else {"bg": bg, "fg": fg}
        return tk.Button(parent, text=text, relief="flat", command=cmd, **opts, **kw)

    def set_btn_state(self, btn, enabled: bool, bg: str, fg: str):
        btn.config(state="normal" if enabled else "disabled")
        if not IS_MAC:
            btn.config(bg=bg if enabled else DISABLED_BG, fg=fg if enabled else DISABLED_FG)

    def build_ui(self):
        tk.Label(self.root, text="TIMEORA", font=(FONT, 20, "bold"), bg=BG, fg=ACCENT).pack(pady=(0, 2))
        tk.Label(self.root, text="Focus better. Achieve more.", font=(FONT, 9, "italic"), bg=BG, fg="#94A3B8").pack(pady=(0, 10))

        mode_row = tk.Frame(self.root, bg=BG)
        mode_row.pack(pady=(0, 6))
        self.btn_focus = self.make_button(
            mode_row, "🎯 Tập trung", ACCENT, BG, lambda: self.timer.set_mode("focus"),
            width=12, font=(FONT, 9, "bold"), pady=4
        )
        self.btn_focus.pack(side="left", padx=4)
        self.btn_break = self.make_button(
            mode_row, f"☕ Nghỉ ngắn ({BREAK_MINUTES}p)", BTN, FG, lambda: self.timer.set_mode("break"),
            width=15, font=(FONT, 9, "bold"), pady=4
        )
        self.btn_break.pack(side="left", padx=4)

        self.timer_label = tk.Label(self.root, text="25:00", font=(MONO, 52, "bold"), bg=BG, fg=FG)
        self.timer_label.pack(pady=(6, 0))
        self.status_label = tk.Label(self.root, text="", font=(FONT, 10, "bold"), bg=BG)
        self.status_label.pack(pady=(0, 8))

        preset_row = tk.Frame(self.root, bg=BG)
        preset_row.pack(pady=6)
        for m in PRESETS:
            btn = self.make_button(
                preset_row, f"⏱ {m}p", BTN, FG, lambda x=m: self.timer.set_minutes(x),
                width=6, font=(FONT, 9, "bold"), pady=4
            )
            btn.pack(side="left", padx=4)
            self.preset_buttons.append(btn)

        custom_row = tk.Frame(self.root, bg=BG)
        custom_row.pack(pady=8)
        tk.Label(custom_row, text="Tùy chỉnh:", font=(FONT, 10), bg=BG, fg=FG).pack(side="left")

        self.min_entry = tk.Entry(
            custom_row, width=4, font=(FONT, 10), justify="center",
            disabledbackground=DISABLED_BG, disabledforeground=DISABLED_FG
        )
        self.min_entry.pack(side="left", padx=(6, 2))
        tk.Label(custom_row, text="p", font=(FONT, 10), bg=BG, fg="#94A3B8").pack(side="left")

        self.sec_entry = tk.Entry(
            custom_row, width=3, font=(FONT, 10), justify="center",
            disabledbackground=DISABLED_BG, disabledforeground=DISABLED_FG
        )
        self.sec_entry.pack(side="left", padx=(6, 2))
        tk.Label(custom_row, text="s", font=(FONT, 10), bg=BG, fg="#94A3B8").pack(side="left")

        self.min_entry.bind("<Return>", lambda _: self.apply_custom())
        self.sec_entry.bind("<Return>", lambda _: self.apply_custom())
        self.btn_apply = self.make_button(
            custom_row, "✓ Đặt", BTN, FG, self.apply_custom, font=(FONT, 9, "bold"), padx=10, pady=2
        )
        self.btn_apply.pack(side="left", padx=(8, 0))

        ctrl_row = tk.Frame(self.root, bg=BG)
        ctrl_row.pack(pady=12)
        self.btn_start = self.make_button(
            ctrl_row, "▶ Bắt đầu", "#22C55E", "#052E16", self.timer.start,
            width=10, font=(FONT, 10, "bold"), pady=5
        )
        self.btn_start.pack(side="left", padx=4)
        self.btn_pause = self.make_button(
            ctrl_row, "⏸ Tạm dừng", "#F59E0B", "#451A03", self.timer.toggle_pause,
            width=11, font=(FONT, 10, "bold"), pady=5
        )
        self.btn_pause.pack(side="left", padx=4)
        self.btn_reset = self.make_button(
            ctrl_row, "↺ Đặt lại", "#EF4444", FG, self.timer.reset,
            width=10, font=(FONT, 10, "bold"), pady=5
        )
        self.btn_reset.pack(side="left", padx=4)

        self.session_label = tk.Label(self.root, text="Hoàn thành: 0 phiên (0 phút)", font=(FONT, 10), bg=BG, fg="#CBD5E1")
        self.session_label.pack(pady=(4, 8))

        opt_row = tk.Frame(self.root, bg=BG)
        opt_row.pack()
        tk.Checkbutton(
            opt_row, text="🔊 Âm thanh", variable=self.sound_enabled, font=(FONT, 9),
            bg=BG, fg="#CBD5E1", selectcolor=BTN, activebackground=BG, activeforeground=FG
        ).pack(side="left", padx=8)
        tk.Checkbutton(
            opt_row, text="📌 Ghim cửa sổ", variable=self.topmost, font=(FONT, 9),
            bg=BG, fg="#CBD5E1", selectcolor=BTN, activebackground=BG, activeforeground=FG,
            command=lambda: self.root.attributes("-topmost", self.topmost.get())
        ).pack(side="left", padx=8)

        tk.Label(self.root, text="Phím tắt: Space (Chạy/Dừng) • R (Đặt lại)", font=(FONT, 8), bg=BG, fg="#94A3B8").pack(pady=(6, 4))

        credit = tk.Label(
            self.root, text="Contact / GitHub: dnbbbbbb", font=(FONT, 8, "underline"),
            bg=BG, fg="#64748B", cursor="hand2"
        )
        credit.pack()
        credit.bind("<Button-1>", lambda _: webbrowser.open("https://github.com/dnbbbbbb"))

    def apply_custom(self):
        if self.timer.state != "ready":
            return
        raw_min = self.min_entry.get().strip()
        raw_sec = self.sec_entry.get().strip()
        if not raw_min and not raw_sec:
            messagebox.showwarning("Lỗi", "Nhập số phút hoặc giây để đặt thời gian.")
            return
        if (raw_min and not raw_min.isdigit()) or (raw_sec and not raw_sec.isdigit()):
            messagebox.showwarning("Lỗi", "Chỉ nhập số nguyên không âm.")
            return

        mins = int(raw_min) if raw_min else 0
        secs = int(raw_sec) if raw_sec else 0
        total = mins * 60 + secs
        if total < 1 or total > MAX_SECONDS:
            messagebox.showwarning("Lỗi", "Thời gian cần nằm trong khoảng 1 giây đến 180 phút.")
            return

        self.timer.set_mode("focus", total)
        self.min_entry.delete(0, tk.END)
        self.sec_entry.delete(0, tk.END)
        self.root.focus()

    def on_key(self, event):
        if isinstance(event.widget, tk.Entry):
            return
        if event.keysym == "space":
            self.timer.start() if self.timer.state == "ready" else self.timer.toggle_pause()
        elif event.keysym.lower() == "r" and self.timer.state != "ready":
            self.timer.reset()

    def update_display(self):
        state = self.timer.state
        is_ready = state == "ready"
        is_focus = self.timer.mode == "focus"

        self.timer_label.config(text=self.timer.format_time(), fg=self.timer.get_time_color())
        status_text, status_color = STATUS_STYLES[state]
        self.status_label.config(text=status_text, fg=status_color)

        self.set_btn_state(self.btn_focus, is_ready, ACCENT if is_focus else BTN, BG if is_focus else FG)
        self.set_btn_state(self.btn_break, is_ready, BTN if is_focus else "#22C55E", FG if is_focus else "#052E16")
        for btn in self.preset_buttons:
            self.set_btn_state(btn, is_ready, BTN, FG)

        entry_state = "normal" if is_ready else "disabled"
        self.min_entry.config(state=entry_state)
        self.sec_entry.config(state=entry_state)
        self.set_btn_state(self.btn_apply, is_ready, BTN, FG)

        self.set_btn_state(self.btn_start, is_ready, "#22C55E", "#052E16")
        if state == "paused":
            self.btn_pause.config(text="▶ Hủy dừng")
            self.set_btn_state(self.btn_pause, True, ACCENT, BG)
        else:
            self.btn_pause.config(text="⏸ Tạm dừng")
            self.set_btn_state(self.btn_pause, not is_ready, "#F59E0B", "#451A03")
        self.set_btn_state(self.btn_reset, not is_ready, "#EF4444", FG)

    def on_session_done(self):
        sound.play_done_sound(self.root, self.sound_enabled.get())
        if self.timer.mode == "focus":
            total_text = format_duration(self.timer.total_seconds)
            done_text = format_duration(self.timer.duration_seconds)
            self.session_label.config(text=f"Hoàn thành: {self.timer.sessions} phiên ({total_text})")
            messagebox.showinfo("Hoàn thành!", f"Bạn đã hoàn thành phiên tập trung {done_text}.")
        else:
            messagebox.showinfo("Hết giờ nghỉ!", "Sẵn sàng quay lại tập trung nhé.")
        self.timer.reset()


if __name__ == "__main__":
    root = tk.Tk()
    TimeoraApp(root)
    root.mainloop()
