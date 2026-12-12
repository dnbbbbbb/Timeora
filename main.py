import sys

sys.dont_write_bytecode = True

import ctypes
import tkinter as tk
import webbrowser
from tkinter import messagebox

import sound
from timer import BREAK_MINUTES, MAX_HOURS, MAX_SECONDS, PRESETS, FocusTimer, format_duration

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

FONT, MONO = "Segoe UI", "Consolas"
BG = "#1E1E2E"
SURFACE = "#26263A"
SURFACE_HOVER = "#2E2E46"
CARD_LOCKED = "#222234"
BORDER = "#383854"
FG = "#F8FAFC"
MUTED = "#94A3B8"
DIM = "#64748B"
ACCENT = "#38BDF8"
BTN = "#334155"
DISABLED_BG, DISABLED_FG = "#262637", "#64748B"

PRIMARY_STYLES = {
    "ready": ("▶ Bắt đầu", "#22C55E", "#052E16", "#16A34A"),
    "running": ("⏸ Tạm dừng", "#F59E0B", "#451A03", "#D97706"),
    "paused": ("▶ Tiếp tục", "#38BDF8", "#082F49", "#0EA5E9"),
}

STATUS_STYLES = {
    "ready": ("● Sẵn sàng", "#94A3B8"),
    "running": ("▶ Đang chạy", "#22C55E"),
    "paused": ("⏸ Tạm dừng", "#F59E0B"),
}


def blend_hex(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


def draw_rounded_rect(canvas: tk.Canvas, x1, y1, x2, y2, r, **kw):
    points = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kw)


class ScrollWheelColumn(tk.Canvas):
    """Smooth drum-style scrollable number column for hours / minutes / seconds."""

    def __init__(self, parent, max_val: int, value: int, scale: float, on_change):
        self.scale = scale
        self.w = int(84 * scale)
        self.h = int(124 * scale)
        self.step_px = 38 * scale
        self.radius = int(14 * scale)

        super().__init__(
            parent,
            width=self.w,
            height=self.h,
            bg=BG,
            highlightthickness=0,
            bd=0,
        )

        self.max_val = max_val
        self.value = value
        self.on_change = on_change
        self.fg_color = FG
        self.interactive = True
        self.hovered = False

        self.offset = 0.0
        self._anim_id = None
        self._drag_y = None
        self._dragged = False
        self._wheel_accum = 0

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)

        self.redraw()

    def _on_enter(self, _):
        self.hovered = True
        self._update_cursor()
        self.redraw()

    def _on_leave(self, _):
        self.hovered = False
        self.config(cursor="")
        self.redraw()

    def _update_cursor(self):
        self.config(cursor="sb_v_double_arrow" if (self.interactive and self.hovered) else "")

    def _on_press(self, event):
        if not self.interactive:
            return
        self._drag_y = event.y
        self._dragged = False

    def _on_drag(self, event):
        if not self.interactive or self._drag_y is None:
            return
        threshold = 22 * self.scale
        dy = event.y - self._drag_y
        if abs(dy) >= threshold:
            steps = int(dy / threshold)
            self._drag_y += steps * threshold
            self._dragged = True
            self.step(-steps)

    def _on_release(self, event):
        if not self.interactive:
            self._drag_y = None
            return
        if not self._dragged:
            cy = self.h / 2
            if event.y < cy - 20 * self.scale:
                self.step(-1)
            elif event.y > cy + 20 * self.scale:
                self.step(1)
        self._drag_y = None
        self._dragged = False

    def handle_wheel(self, delta: int):
        if not self.interactive or delta == 0:
            return
        self._wheel_accum += delta
        if abs(self._wheel_accum) >= 120:
            steps = int(self._wheel_accum / 120)
            self._wheel_accum -= steps * 120
            self.step(steps)
        elif abs(delta) < 120:
            step = 1 if delta > 0 else -1
            self._wheel_accum = 0
            self.step(step)

    def step(self, delta_val: int):
        if not self.interactive or delta_val == 0:
            return
        mod = self.max_val + 1
        self.value = (self.value + delta_val) % mod
        self.offset = max(-1.8, min(1.8, self.offset + delta_val))
        self._start_anim()
        self.on_change(self.value)

    def set_state(self, value: int, fg_color: str, interactive: bool, animate: bool = True):
        changed = False
        if value != self.value:
            old_val = self.value
            self.value = value
            changed = True
            if animate:
                mod = self.max_val + 1
                diff = (value - old_val) % mod
                direction = 1.0 if 0 < diff <= mod / 2 else -1.0
                self.offset = direction
                self._start_anim()
            else:
                self._stop_anim()
                self.offset = 0.0

        if fg_color != self.fg_color or interactive != self.interactive:
            self.fg_color = fg_color
            self.interactive = interactive
            self._update_cursor()
            changed = True

        if changed:
            self.redraw()

    def _stop_anim(self):
        if self._anim_id is not None:
            self.after_cancel(self._anim_id)
            self._anim_id = None

    def _start_anim(self):
        if self._anim_id is None:
            self._anim_id = self.after(16, self._tick_anim)
        self.redraw()

    def _tick_anim(self):
        self._anim_id = None
        self.offset *= 0.66
        if abs(self.offset) < 0.015:
            self.offset = 0.0
            self.redraw()
            return
        self.redraw()
        self._anim_id = self.after(16, self._tick_anim)

    def redraw(self):
        self.delete("all")
        pad = 2
        cx = self.w / 2
        cy = self.h / 2

        if self.interactive:
            card_bg = SURFACE_HOVER if self.hovered else SURFACE
            outline = ACCENT if self.hovered else BORDER
        else:
            card_bg = CARD_LOCKED
            outline = BORDER if abs(self.offset) > 0.01 else CARD_LOCKED

        draw_rounded_rect(
            self, pad, pad, self.w - pad, self.h - pad, self.radius,
            fill=card_bg, outline=outline, width=1,
        )

        if self.interactive:
            band = 24 * self.scale
            line_col = blend_hex(BORDER, ACCENT, 0.45 if self.hovered else 0.0)
            inset = 10 * self.scale
            self.create_line(inset, cy - band, self.w - inset, cy - band, fill=line_col, width=1)
            self.create_line(inset, cy + band, self.w - inset, cy + band, fill=line_col, width=1)

        mod = self.max_val + 1
        if self.interactive:
            slots = (-2, -1, 0, 1, 2)
        elif abs(self.offset) > 0.01:
            slots = (-1, 0) if self.offset > 0 else (0, 1)
        else:
            slots = (0,)

        for k in slots:
            pos = k + self.offset
            dist = abs(pos)
            if dist > 1.65:
                continue
            y = cy + pos * self.step_px
            num = (self.value + k) % mod

            if self.interactive:
                font_size = max(12, int(round(32 - 17 * min(dist, 1.0))))
                weight = "bold" if dist < 0.45 else "normal"
                fade = min(1.0, dist * 0.72)
                color = blend_hex(self.fg_color, card_bg, fade)
            else:
                font_size = max(16, int(round(34 - 14 * min(dist, 1.0))))
                weight = "bold"
                fade = min(1.0, dist * 1.15)
                color = blend_hex(self.fg_color, card_bg, fade)

            self.create_text(
                cx, y,
                text=f"{num:02d}",
                font=(MONO, font_size, weight),
                fill=color,
            )


class ScrollTimerWidget(tk.Frame):
    """Three-column interactive HH:MM:SS scroll wheel timer display."""

    def __init__(self, parent, root: tk.Tk, on_time_change):
        super().__init__(parent, bg=BG)
        self.on_time_change = on_time_change

        try:
            scale = max(1.0, root.winfo_fpixels("1i") / 96.0)
        except Exception:
            scale = 1.0

        wheels_row = tk.Frame(self, bg=BG)
        wheels_row.pack()

        self.hour_wheel = ScrollWheelColumn(wheels_row, MAX_HOURS, 0, scale, self._emit_time)
        self.min_wheel = ScrollWheelColumn(wheels_row, 59, 25, scale, self._emit_time)
        self.sec_wheel = ScrollWheelColumn(wheels_row, 59, 0, scale, self._emit_time)

        self.colon1 = tk.Label(wheels_row, text=":", font=(MONO, 30, "bold"), bg=BG, fg=FG)
        self.colon2 = tk.Label(wheels_row, text=":", font=(MONO, 30, "bold"), bg=BG, fg=FG)

        self._pack_unit(wheels_row, self.hour_wheel, "giờ", 0)
        self.colon1.grid(row=0, column=1, padx=3, pady=(0, 4))
        self._pack_unit(wheels_row, self.min_wheel, "phút", 2)
        self.colon2.grid(row=0, column=3, padx=3, pady=(0, 4))
        self._pack_unit(wheels_row, self.sec_wheel, "giây", 4)

        self.hint_label = tk.Label(
            self,
            text="↕ Cuộn chuột trên giờ / phút / giây để chỉnh nhanh",
            font=(FONT, 8),
            bg=BG,
            fg=DIM,
        )
        self.hint_label.pack(pady=(5, 0))

    def _pack_unit(self, parent, wheel: ScrollWheelColumn, unit_text: str, col: int):
        wheel.grid(row=0, column=col)
        tk.Label(parent, text=unit_text, font=(FONT, 8), bg=BG, fg=MUTED).grid(row=1, column=col, pady=(3, 0))

    def _emit_time(self, _):
        total = self.hour_wheel.value * 3600 + self.min_wheel.value * 60 + self.sec_wheel.value
        self.on_time_change(total)

    def set_hms(self, h: int, m: int, s: int, fg_color: str, interactive: bool, animate: bool = True):
        self.hour_wheel.set_state(h, fg_color, interactive, animate=animate)
        self.min_wheel.set_state(m, fg_color, interactive, animate=animate)
        self.sec_wheel.set_state(s, fg_color, interactive, animate=animate)
        self.colon1.config(fg=fg_color)
        self.colon2.config(fg=fg_color)
        self.hint_label.config(
            text="↕ Cuộn chuột trên giờ / phút / giây để chỉnh nhanh" if interactive else ""
        )


class TimeoraApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Timeora")
        self.root.configure(bg=BG, padx=24, pady=16)
        self.root.resizable(False, False)

        self.sound_enabled = tk.BooleanVar(value=True)
        self.topmost = tk.BooleanVar(value=False)
        self.active_tab = "timer"
        self.preset_buttons = []
        self._initialized = False

        self.timer = FocusTimer(root, self.update_display, self.on_session_done)

        self.build_ui()
        self.update_display()
        self._initialized = True

        self.root.bind("<Key>", self.on_key)
        self.root.bind_all("<MouseWheel>", self.on_mousewheel)
        self.root.bind_all("<Button-4>", lambda e: self._dispatch_wheel(e, 120))
        self.root.bind_all("<Button-5>", lambda e: self._dispatch_wheel(e, -120))

    def make_button(self, parent, text, bg, fg, cmd, **kw):
        kw.setdefault("cursor", "hand2")
        kw.setdefault("bd", 0)
        kw.setdefault("highlightthickness", 0)
        return tk.Button(parent, text=text, bg=bg, fg=fg, relief="flat", command=cmd, **kw)

    def make_entry(self, parent, width):
        entry = tk.Entry(
            parent,
            width=width,
            font=(FONT, 10),
            justify="center",
            bg=BG,
            fg=FG,
            insertbackground=FG,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=ACCENT,
            disabledbackground=DISABLED_BG,
            disabledforeground=DISABLED_FG,
        )
        entry.bind("<Return>", lambda _: self.apply_custom())
        return entry

    def make_checkbox(self, parent, text, var, bg=SURFACE, cmd=None):
        return tk.Checkbutton(
            parent,
            text=text,
            variable=var,
            font=(FONT, 9),
            bg=bg,
            fg="#E2E8F0",
            selectcolor=BTN,
            activebackground=bg,
            activeforeground=FG,
            cursor="hand2",
            anchor="w",
            command=cmd,
        )

    def set_btn_state(self, btn, enabled: bool, bg: str, fg: str, active_bg: str | None = None):
        btn.config(
            state="normal" if enabled else "disabled",
            bg=bg if enabled else DISABLED_BG,
            fg=fg if enabled else DISABLED_FG,
            activebackground=active_bg or bg,
            activeforeground=fg,
            cursor="hand2" if enabled else "arrow",
        )

    def build_ui(self):
        # --- Top Header Bar with Settings Icon on Top-Left ---
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", pady=(0, 10))
        header.grid_columnconfigure(0, minsize=40)
        header.grid_columnconfigure(1, weight=1)
        header.grid_columnconfigure(2, minsize=40)

        self.btn_settings = self.make_button(
            header,
            "⚙",
            SURFACE,
            MUTED,
            self.toggle_settings,
            font=(FONT, 13),
            width=3,
            pady=2,
            activebackground=SURFACE_HOVER,
            activeforeground=FG,
        )
        self.btn_settings.grid(row=0, column=0, sticky="nw")
        self.btn_settings.bind("<Enter>", lambda _: self._style_settings_btn(hovered=True))
        self.btn_settings.bind("<Leave>", lambda _: self._style_settings_btn(hovered=False))

        title_box = tk.Frame(header, bg=BG)
        title_box.grid(row=0, column=1)
        tk.Label(title_box, text="TIMEORA", font=(FONT, 19, "bold"), bg=BG, fg=ACCENT).pack()
        self.subtitle_label = tk.Label(
            title_box,
            text="Focus better. Achieve more.",
            font=(FONT, 9, "italic"),
            bg=BG,
            fg=MUTED,
        )
        self.subtitle_label.pack()

        tk.Frame(header, bg=BG, width=40, height=1).grid(row=0, column=2)

        # --- Stacked Tab Container (Timer Tab & Settings Tab) ---
        self.content = tk.Frame(self.root, bg=BG)
        self.content.pack(fill="both", expand=True)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.timer_tab = tk.Frame(self.content, bg=BG)
        self.settings_tab = tk.Frame(self.content, bg=BG)
        self.timer_tab.grid(row=0, column=0, sticky="nsew")
        self.settings_tab.grid(row=0, column=0, sticky="nsew")

        self._build_timer_tab()
        self._build_settings_tab()

        self.timer_tab.tkraise()
        self._style_settings_btn()

    def _build_timer_tab(self):
        tab = self.timer_tab

        mode_row = tk.Frame(tab, bg=BG)
        mode_row.pack(pady=(0, 10))
        self.btn_focus = self.make_button(
            mode_row, "🎯 Tập trung", ACCENT, BG, lambda: self.timer.set_mode("focus"),
            width=12, font=(FONT, 9, "bold"), pady=5,
        )
        self.btn_focus.pack(side="left", padx=4)
        self.btn_break = self.make_button(
            mode_row, f"☕ Nghỉ ngắn ({BREAK_MINUTES}p)", BTN, FG, lambda: self.timer.set_mode("break"),
            width=15, font=(FONT, 9, "bold"), pady=5,
        )
        self.btn_break.pack(side="left", padx=4)

        self.scroll_timer = ScrollTimerWidget(tab, self.root, self.on_wheel_time_change)
        self.scroll_timer.pack(pady=(4, 4))

        self.status_label = tk.Label(tab, text="", font=(FONT, 10, "bold"), bg=BG)
        self.status_label.pack(pady=(2, 8))

        preset_row = tk.Frame(tab, bg=BG)
        preset_row.pack(pady=4)
        for m in PRESETS:
            btn = self.make_button(
                preset_row, f"⏱ {m}p", BTN, FG, lambda x=m: self.timer.set_minutes(x),
                width=6, font=(FONT, 9, "bold"), pady=4,
            )
            btn.pack(side="left", padx=4)
            self.preset_buttons.append(btn)

        # Compact 2-button controls: Start/Pause/Resume + Reset
        ctrl_row = tk.Frame(tab, bg=BG)
        ctrl_row.pack(pady=(14, 10))
        self.btn_primary = self.make_button(
            ctrl_row, "▶ Bắt đầu", "#22C55E", "#052E16", self.timer.toggle_play,
            width=13, font=(FONT, 10, "bold"), pady=7,
        )
        self.btn_primary.pack(side="left", padx=6)

        self.btn_reset = self.make_button(
            ctrl_row, "↺ Đặt lại", "#EF4444", FG, self.timer.reset,
            width=11, font=(FONT, 10, "bold"), pady=7,
        )
        self.btn_reset.pack(side="left", padx=6)

        self.session_label = tk.Label(
            tab, text="Hoàn thành: 0 phiên (0 phút)", font=(FONT, 9), bg=BG, fg="#CBD5E1",
        )
        self.session_label.pack(pady=(4, 2))

    def _build_settings_tab(self):
        tab = self.settings_tab

        # Card 1: General Options
        card1 = self._make_card(tab, "Cài đặt chung")
        self.make_checkbox(card1, "🔊  Âm thanh thông báo khi hết giờ", self.sound_enabled).pack(fill="x", pady=(2, 4))
        self.make_checkbox(
            card1,
            "📌  Ghim cửa sổ luôn nổi (Always on top)",
            self.topmost,
            cmd=lambda: self.root.attributes("-topmost", self.topmost.get()),
        ).pack(fill="x", pady=(0, 2))

        # Card 2: Manual Custom Duration
        card2 = self._make_card(tab, "Đặt thời gian thủ công")
        input_row = tk.Frame(card2, bg=SURFACE)
        input_row.pack(fill="x", pady=(4, 2))

        self.hour_entry = self.make_entry(input_row, width=3)
        self.hour_entry.pack(side="left", padx=(0, 2))
        tk.Label(input_row, text="g", font=(FONT, 9), bg=SURFACE, fg=MUTED).pack(side="left", padx=(0, 8))

        self.min_entry = self.make_entry(input_row, width=3)
        self.min_entry.pack(side="left", padx=(0, 2))
        tk.Label(input_row, text="p", font=(FONT, 9), bg=SURFACE, fg=MUTED).pack(side="left", padx=(0, 8))

        self.sec_entry = self.make_entry(input_row, width=3)
        self.sec_entry.pack(side="left", padx=(0, 2))
        tk.Label(input_row, text="s", font=(FONT, 9), bg=SURFACE, fg=MUTED).pack(side="left", padx=(0, 10))

        self.btn_apply = self.make_button(
            input_row, "✓ Áp dụng", ACCENT, BG, self.apply_custom,
            font=(FONT, 9, "bold"), padx=10, pady=3,
        )
        self.btn_apply.pack(side="right")

        self.custom_note = tk.Label(
            card2, text="", font=(FONT, 8), bg=SURFACE, fg=MUTED, anchor="w",
        )
        self.custom_note.pack(fill="x", pady=(4, 0))

        # Card 3: Shortcuts & About
        card3 = self._make_card(tab, "Phím tắt & Thông tin")
        shortcuts = [
            "• Space: Bắt đầu / Tạm dừng / Tiếp tục",
            "• R: Đặt lại đồng hồ   • Esc: Đóng cài đặt",
            "• Cuộn chuột trên giờ / phút / giây để chỉnh nhanh",
        ]
        for line in shortcuts:
            tk.Label(card3, text=line, font=(FONT, 8), bg=SURFACE, fg="#CBD5E1", anchor="w").pack(fill="x", pady=1)

        credit = tk.Label(
            card3,
            text="Contact / GitHub: dnbbbbbb",
            font=(FONT, 8, "underline"),
            bg=SURFACE,
            fg=ACCENT,
            cursor="hand2",
            anchor="w",
        )
        credit.pack(fill="x", pady=(6, 0))
        credit.bind("<Button-1>", lambda _: webbrowser.open("https://github.com/dnbbbbbb"))

        # Back button
        self.make_button(
            tab, "← Quay lại đồng hồ", BTN, FG, self.toggle_settings,
            font=(FONT, 9, "bold"), padx=14, pady=6, activebackground="#475569", activeforeground=FG,
        ).pack(pady=(10, 0))

    def _make_card(self, parent, title: str) -> tk.Frame:
        card = tk.Frame(
            parent,
            bg=SURFACE,
            padx=12,
            pady=10,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        card.pack(fill="x", pady=(0, 10))
        tk.Label(card, text=title, font=(FONT, 9, "bold"), bg=SURFACE, fg=ACCENT, anchor="w").pack(fill="x", pady=(0, 4))
        return card

    def _style_settings_btn(self, hovered: bool = False):
        if self.active_tab == "settings":
            self.btn_settings.config(bg=ACCENT, fg=BG)
        else:
            self.btn_settings.config(
                bg=SURFACE_HOVER if hovered else SURFACE,
                fg=FG if hovered else MUTED,
            )

    def toggle_settings(self):
        if self.active_tab == "timer":
            self.active_tab = "settings"
            self.settings_tab.tkraise()
            self.subtitle_label.config(text="Cài đặt ứng dụng")
        else:
            self.active_tab = "timer"
            self.timer_tab.tkraise()
            self.subtitle_label.config(text="Focus better. Achieve more.")
            self.root.focus()
        self._style_settings_btn()

    def on_wheel_time_change(self, total_seconds: int):
        if self.timer.state != "ready":
            return
        self.timer.set_duration(total_seconds)

    def on_mousewheel(self, event):
        self._dispatch_wheel(event, event.delta)

    def _dispatch_wheel(self, event, delta: int):
        if self.active_tab != "timer" or self.timer.state != "ready":
            return
        widget = self.root.winfo_containing(event.x_root, event.y_root)
        if isinstance(widget, ScrollWheelColumn):
            widget.handle_wheel(delta)

    def apply_custom(self):
        if self.timer.state != "ready":
            return
        raw_hour = self.hour_entry.get().strip()
        raw_min = self.min_entry.get().strip()
        raw_sec = self.sec_entry.get().strip()
        if not raw_hour and not raw_min and not raw_sec:
            messagebox.showwarning("Lỗi", "Nhập giờ, phút hoặc giây để đặt thời gian.")
            return
        if (
            (raw_hour and not raw_hour.isdigit())
            or (raw_min and not raw_min.isdigit())
            or (raw_sec and not raw_sec.isdigit())
        ):
            messagebox.showwarning("Lỗi", "Chỉ nhập số nguyên không âm.")
            return

        total = (
            (int(raw_hour) if raw_hour else 0) * 3600
            + (int(raw_min) if raw_min else 0) * 60
            + (int(raw_sec) if raw_sec else 0)
        )
        if not (1 <= total <= MAX_SECONDS):
            messagebox.showwarning("Lỗi", "Thời gian cần nằm trong khoảng 1 giây đến 23 giờ 59 phút 59 giây.")
            return

        self.timer.set_mode("focus", total)
        self.hour_entry.delete(0, tk.END)
        self.min_entry.delete(0, tk.END)
        self.sec_entry.delete(0, tk.END)
        if self.active_tab == "settings":
            self.toggle_settings()

    def on_key(self, event):
        if event.keysym == "Escape" and self.active_tab == "settings":
            self.toggle_settings()
            return
        if isinstance(event.widget, tk.Entry):
            return
        if event.keysym == "space":
            self.timer.toggle_play()
        elif event.keysym.lower() == "r" and self.timer.state != "ready":
            self.timer.reset()

    def update_display(self):
        state = self.timer.state
        is_ready = state == "ready"
        is_focus = self.timer.mode == "focus"
        has_time = self.timer.seconds_left > 0

        h, m, s = self.timer.get_hms()
        self.scroll_timer.set_hms(
            h, m, s,
            fg_color=self.timer.get_time_color(),
            interactive=is_ready,
            animate=self._initialized,
        )

        if is_ready and not has_time:
            self.status_label.config(text="● Chọn thời gian lớn hơn 0", fg="#F87171")
        else:
            status_text, status_color = STATUS_STYLES[state]
            self.status_label.config(text=status_text, fg=status_color)

        self.set_btn_state(self.btn_focus, is_ready, ACCENT if is_focus else BTN, BG if is_focus else FG)
        self.set_btn_state(self.btn_break, is_ready, BTN if is_focus else "#22C55E", FG if is_focus else "#052E16")
        for btn in self.preset_buttons:
            self.set_btn_state(btn, is_ready, BTN, FG)

        entry_state = "normal" if is_ready else "disabled"
        self.hour_entry.config(state=entry_state)
        self.min_entry.config(state=entry_state)
        self.sec_entry.config(state=entry_state)
        self.set_btn_state(self.btn_apply, is_ready, ACCENT, BG, "#0EA5E9")
        self.custom_note.config(
            text="Đang chạy/tạm dừng — nhấn Đặt lại để thay đổi thời gian." if not is_ready else ""
        )

        p_text, p_bg, p_fg, p_active = PRIMARY_STYLES[state]
        self.btn_primary.config(text=p_text)
        primary_enabled = has_time if is_ready else True
        self.set_btn_state(self.btn_primary, primary_enabled, p_bg, p_fg, p_active)

        self.set_btn_state(self.btn_reset, not is_ready, "#EF4444", FG, "#DC2626")

    def on_session_done(self):
        sound.play_done_sound(self.sound_enabled.get())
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
