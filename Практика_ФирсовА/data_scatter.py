"""data_scatter.py - первичная визуализация данных в виде точечной диаграммы."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from dataset import df, COUNT_COLUMNS

STUDENT_ID = "26519685"
MARKERS = {0:"o",1:"s",2:"^",3:"v",4:"D",5:"P",6:"*",7:"X",8:"+",9:"x"}

def recursive_digit_sum(value: str) -> int:
    total = sum(int(ch) for ch in value if ch.isdigit())
    while total > 9:
        total = sum(int(ch) for ch in str(total))
    return total

MARKER_CODE = recursive_digit_sum(STUDENT_ID)
MARKER = MARKERS[MARKER_CODE]

class ScatterApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Первичная визуализация данных")
        self.geometry("960x620")
        self.numeric_columns = [c for c in COUNT_COLUMNS if c in df.columns]
        self._build_interface()
        self.draw_plot()

    def _build_interface(self) -> None:
        controls = ttk.Frame(self, padding=10)
        controls.pack(side=tk.LEFT, fill=tk.Y)
        ttk.Label(controls, text="Ось X").pack(anchor="w")
        self.x_var = tk.StringVar(value=self.numeric_columns[0])
        ttk.Combobox(controls, values=self.numeric_columns, textvariable=self.x_var, state="readonly").pack(fill=tk.X)
        ttk.Label(controls, text="Ось Y").pack(anchor="w", pady=(10, 0))
        self.y_var = tk.StringVar(value=self.numeric_columns[1])
        ttk.Combobox(controls, values=self.numeric_columns, textvariable=self.y_var, state="readonly").pack(fill=tk.X)
        ttk.Button(controls, text="Построить график", command=self.draw_plot).pack(fill=tk.X, pady=12)
        ttk.Button(controls, text="Сохранить PNG", command=self.save_plot).pack(fill=tk.X)
        self.status = ttk.Label(controls, text=f"Маркер: {MARKER} (код {MARKER_CODE})", wraplength=180)
        self.status.pack(anchor="w", pady=20)
        self.figure = Figure(figsize=(6.8, 5.2), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    def draw_plot(self) -> None:
        x_col, y_col = self.x_var.get(), self.y_var.get()
        self.ax.clear()
        self.ax.scatter(df[x_col], df[y_col], marker=MARKER)
        self.ax.set_title(f"Зависимость {y_col} от {x_col}")
        self.ax.set_xlabel(x_col)
        self.ax.set_ylabel(y_col)
        self.ax.grid(True, alpha=0.35)
        self.canvas.draw_idle()
        self.status.config(text=f"Построено: X={x_col}, Y={y_col}; маркер {MARKER}")

    def save_plot(self) -> None:
        file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")])
        if file_path:
            self.figure.savefig(file_path, dpi=150, bbox_inches="tight")
            messagebox.showinfo("Сохранение", f"График сохранен: {Path(file_path).name}")

if __name__ == "__main__":
    ScatterApp().mainloop()
