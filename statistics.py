"""statistics.py - Biểu đồ thống kê Matplotlib cho Timeora."""

import tkinter as tk
from tkinter import messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


def show_chart(parent, history: list[int]):
    """Vẽ biểu đồ cột thời lượng các phiên đã hoàn thành trong lần chạy hiện tại."""
    if not history:
        messagebox.showinfo("Thống kê", "Chưa có phiên nào hoàn thành.")
        return

    win = tk.Toplevel(parent)
    win.title("Timeora - Thống kê")
    win.resizable(False, False)

    labels = [f"Phiên {i + 1}" for i in range(len(history))]
    dpi = int(win.winfo_fpixels("1i"))  # Đồng bộ DPI thật của màn hình để biểu đồ sắc nét
    fig = Figure(figsize=(5.5, 3.6), dpi=dpi)
    ax = fig.add_subplot(111)

    bars = ax.bar(labels, history, color="#38BDF8", width=0.5)
    ax.set_title(f"Tổng: {len(history)} phiên ({sum(history)} phút)")
    ax.set_ylabel("Thời lượng (phút)")
    ax.set_ylim(0, max(history) * 1.2)
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)

    for bar, mins in zip(bars, history):
        ax.text(bar.get_x() + bar.get_width() / 2, mins, f"{mins}p", ha="center", va="bottom")

    fig.tight_layout()
    FigureCanvasTkAgg(fig, master=win).get_tk_widget().pack()
