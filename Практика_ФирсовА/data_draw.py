"""data_draw.py - визуализация с режимом рисования поверх графика."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk, colorchooser, filedialog, messagebox
from pathlib import Path
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from dataset import df, COUNT_COLUMNS

STUDENT_ID = "26519685"
DEFAULT_LINE_WIDTH = sum(int(ch) for ch in STUDENT_ID)
while DEFAULT_LINE_WIDTH > 9:
    DEFAULT_LINE_WIDTH = sum(int(ch) for ch in str(DEFAULT_LINE_WIDTH))
DEFAULT_LINE_WIDTH += 1
DEFAULT_COLOR = f"#{int(STUDENT_ID[-6:-4]):02x}{int(STUDENT_ID[-4:-2]):02x}{int(STUDENT_ID[-2:]):02x}"

class DrawApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Модификация графиков")
        self.geometry("1050x680")
        self.numeric_columns = [c for c in COUNT_COLUMNS if c in df.columns]
        self.drawing_enabled = False
        self.current_line = None
        self.lines = []
        self.color = DEFAULT_COLOR
        self.width = tk.IntVar(value=DEFAULT_LINE_WIDTH)
        self._build_interface()
        self.draw_plot()

    def _build_interface(self) -> None:
        panel = ttk.Frame(self, padding=10)
        panel.pack(side=tk.LEFT, fill=tk.Y)
        self.x_var = tk.StringVar(value=self.numeric_columns[0])
        self.y_var = tk.StringVar(value=self.numeric_columns[1])
        ttk.Label(panel, text="Ось X").pack(anchor="w")
        ttk.Combobox(panel, values=self.numeric_columns, textvariable=self.x_var, state="readonly").pack(fill=tk.X)
        ttk.Label(panel, text="Ось Y").pack(anchor="w", pady=(8, 0))
        ttk.Combobox(panel, values=self.numeric_columns, textvariable=self.y_var, state="readonly").pack(fill=tk.X)
        ttk.Button(panel, text="Построить график", command=self.draw_plot).pack(fill=tk.X, pady=8)
        self.draw_btn = ttk.Button(panel, text="Включить рисование", command=self.toggle_drawing)
        self.draw_btn.pack(fill=tk.X, pady=5)
        ttk.Button(panel, text="Выбрать цвет", command=self.choose_color).pack(fill=tk.X)
        ttk.Label(panel, text="Толщина линии").pack(anchor="w", pady=(8, 0))
        ttk.Spinbox(panel, from_=1, to=20, textvariable=self.width).pack(fill=tk.X)
        ttk.Button(panel, text="Отменить линию (Ctrl+Z)", command=self.undo_last).pack(fill=tk.X, pady=8)
        ttk.Button(panel, text="Сохранить PNG", command=self.save_plot).pack(fill=tk.X)
        self.status = ttk.Label(panel, text="Режим рисования выключен", wraplength=190)
        self.status.pack(anchor="w", pady=12)
        self.figure = Figure(figsize=(7.7, 5.7), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        widget = self.canvas.get_tk_widget()
        widget.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.canvas.mpl_connect("button_press_event", self.on_press)
        self.canvas.mpl_connect("motion_notify_event", self.on_motion)
        self.canvas.mpl_connect("button_release_event", self.on_release)
        self.bind("<Control-z>", lambda event: self.undo_last())
        self.bind("<Escape>", lambda event: self.disable_drawing())

    def draw_plot(self) -> None:
        self.ax.clear(); self.lines.clear()
        x_col, y_col = self.x_var.get(), self.y_var.get()
        self.ax.scatter(df[x_col], df[y_col], marker="*")
        self.ax.set_title(f"{y_col} от {x_col}")
        self.ax.set_xlabel(x_col); self.ax.set_ylabel(y_col); self.ax.grid(True, alpha=0.35)
        self.canvas.draw_idle()

    def toggle_drawing(self) -> None:
        self.drawing_enabled = not self.drawing_enabled
        self.draw_btn.config(text="Выключить рисование" if self.drawing_enabled else "Включить рисование")
        self.status.config(text="Режим рисования включен" if self.drawing_enabled else "Режим рисования выключен")

    def disable_drawing(self) -> None:
        if self.drawing_enabled:
            self.toggle_drawing()

    def choose_color(self) -> None:
        picked = colorchooser.askcolor(color=self.color)[1]
        if picked:
            self.color = picked
            self.status.config(text=f"Цвет линии: {self.color}")

    def on_press(self, event) -> None:
        if self.drawing_enabled and event.inaxes == self.ax:
            self.current_line, = self.ax.plot([event.xdata], [event.ydata], color=self.color, linewidth=self.width.get())

    def on_motion(self, event) -> None:
        if self.current_line is not None and event.inaxes == self.ax:
            xdata = list(self.current_line.get_xdata()) + [event.xdata]
            ydata = list(self.current_line.get_ydata()) + [event.ydata]
            self.current_line.set_data(xdata, ydata)
            self.canvas.draw_idle()

    def on_release(self, event) -> None:
        if self.current_line is not None:
            self.lines.append(self.current_line)
            self.current_line = None

    def undo_last(self) -> None:
        if self.lines:
            self.lines.pop().remove()
            self.canvas.draw_idle()
            self.status.config(text="Последняя линия отменена")

    def save_plot(self) -> None:
        file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")])
        if file_path:
            self.figure.savefig(file_path, dpi=150, bbox_inches="tight")
            messagebox.showinfo("Сохранение", f"График с рисунками сохранен: {Path(file_path).name}")

if __name__ == "__main__":
    DrawApp().mainloop()
