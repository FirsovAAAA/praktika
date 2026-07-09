"""dataset.py - подготовка и первичный анализ набора данных."""
from __future__ import annotations

import io
from pathlib import Path
import pandas as pd

DATASET_PATH = Path(__file__).with_name("dataset.csv")
REPORT_PATH = Path(__file__).with_name("report.txt")

COUNT_COLUMNS = [
    "danceability", "energy", "loudness", "speechiness", "acousticness",
    "valence", "tempo", "duration_ms",
]
CATEGORY_COLUMNS = ["title", "artist/s", "key", "mode", "time_signature"]

df = pd.read_csv(DATASET_PATH)


def _dataframe_info(frame: pd.DataFrame) -> str:
    buffer = io.StringIO()
    frame.info(buf=buffer)
    return buffer.getvalue().rstrip()


def build_report(frame: pd.DataFrame = df) -> str:
    """Формирует текстовый отчет по структуре, пропускам и распределениям данных."""
    parts: list[str] = []
    parts.append("РАЗМЕР НАБОРА ДАННЫХ")
    parts.append(str(frame.shape))
    parts.append("\nТИПЫ ДАННЫХ")
    parts.append(_dataframe_info(frame))
    parts.append("\nПРОПУЩЕННЫЕ ЗНАЧЕНИЯ")
    parts.append(frame.isna().sum().to_string())

    numeric_columns = [c for c in COUNT_COLUMNS if c in frame.columns]
    stats = frame[numeric_columns].agg(["mean", "median", "std"]).T
    parts.append("\nСТАТИСТИКА СЧЕТНЫХ КОЛОНОК")
    parts.append("Колонка\tсреднее\tмедиана\tотклонение")
    for column, row in stats.iterrows():
        parts.append(f"{column}>\t{row['mean']:.2f};\t{row['median']:.2f};\t{row['std']:.2f}")

    parts.append("\nЧАСТОТНЫЕ РАСПРЕДЕЛЕНИЯ КАТЕГОРИАЛЬНЫХ КОЛОНОК")
    for column in [c for c in CATEGORY_COLUMNS if c in frame.columns]:
        parts.append(f"\n{column}")
        parts.append(frame[column].value_counts(dropna=False).to_string())
    return "\n".join(parts)


def save_report(text: str, report_path: Path = REPORT_PATH) -> None:
    """Сохраняет отчет в UTF-8."""
    report_path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    report_text = build_report(df)
    print(report_text)
    save_report(report_text)
