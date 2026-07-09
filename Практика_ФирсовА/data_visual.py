"""data_visual.py - расширенная визуализация с несколькими типами графиков."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from dataset import df, COUNT_COLUMNS, CATEGORY_COLUMNS

DEFAULT_CMAP = "PuBuGn"

class VisualApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Улучшенная визуализация данных")
        self.geometry("1040x660")
        self.numeric_columns = [c for c in COUNT_COLUMNS if c in df.columns]
        self.category_columns = [c for c in CATEGORY_COLUMNS if c in df.columns]
        self.all_columns = self.numeric_columns + self.category_columns
        self._build_interface()
        self.draw_plot()

    def _build_interface(self) -> None:
        panel = ttk.Frame(self, padding=10)
        panel.pack(side=tk.LEFT, fill=tk.Y)
        self.chart_type = tk.StringVar(value="Гистограмма")
        self.x_var = tk.StringVar(value=self.numeric_columns[0])
        self.y_var = tk.StringVar(value=self.numeric_columns[1])
        self.cmap_var = tk.StringVar(value=DEFAULT_CMAP)
        for text, var, values in [
            ("Тип графика", self.chart_type, ["Точечная", "Гистограмма", "Круговая", "Столбчатая", "Коробочная"]),
            ("Колонка X / категория", self.x_var, self.all_columns),
            ("Колонка Y / значение", self.y_var, self.numeric_columns),
            ("Цветовая схема", self.cmap_var, ["PuBuGn", "viridis", "plasma", "cividis", "Set3"]),
        ]:
            ttk.Label(panel, text=text).pack(anchor="w")
            ttk.Combobox(panel, values=values, textvariable=var, state="readonly").pack(fill=tk.X, pady=(0, 9))
        ttk.Button(panel, text="Построить", command=self.draw_plot).pack(fill=tk.X, pady=8)
        ttk.Button(panel, text="Сохранить", command=self.save_plot).pack(fill=tk.X)
        self.status = ttk.Label(panel, text="Готово", wraplength=190)
        self.status.pack(anchor="w", pady=12)
        self.figure = Figure(figsize=(7.5, 5.6), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    def draw_plot(self) -> None:
        kind, x_col, y_col, cmap = self.chart_type.get(), self.x_var.get(), self.y_var.get(), self.cmap_var.get()
        self.ax.clear()
        if kind == "Точечная":
            self.ax.scatter(df[x_col], df[y_col], c=df[y_col], cmap=cmap)
            self.ax.set_xlabel(x_col); self.ax.set_ylabel(y_col)
        elif kind == "Гистограмма":
            self.ax.hist(df[y_col].dropna(), bins=10)
            self.ax.set_xlabel(y_col); self.ax.set_ylabel("Частота")
        elif kind == "Круговая":
            values = df[x_col].value_counts().head(8)
            self.ax.pie(values, labels=values.index, autopct="%1.1f%%")
        elif kind == "Столбчатая":
            values = df[x_col].value_counts().head(10)
            self.ax.bar(values.index.astype(str), values.values)
            self.ax.tick_params(axis="x", rotation=35)
        elif kind == "Коробочная":
            groups = [part[y_col].dropna() for _, part in df.groupby(x_col)]
            labels = [str(name) for name, _ in df.groupby(x_col)]
            self.ax.boxplot(groups, labels=labels)
            self.ax.set_xlabel(x_col); self.ax.set_ylabel(y_col)
        self.ax.set_title(f"{kind}: {x_col} / {y_col}")
        self.figure.tight_layout()
        self.canvas.draw_idle()
        self.status.config(text=f"Показан график: {kind}; схема {cmap}")

    def save_plot(self) -> None:
        file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")])
        if file_path:
            self.figure.savefig(file_path, dpi=150, bbox_inches="tight")
            messagebox.showinfo("Сохранение", f"График сохранен: {Path(file_path).name}")

if __name__ == "__main__":
    VisualApp().mainloop()
