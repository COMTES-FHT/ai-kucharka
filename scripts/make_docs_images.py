import os
import tomllib

import matplotlib.pyplot as plt
import pandas as pd

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
IMAGES = os.path.join(ROOT, "docs", "images")
HEADER = "#217346"
STRIPE = "#eef5f0"
EDGE = "#d5d9df"
FONT_SIZE = 11
PAD_INCH = 0.1
ROW_HEIGHT = 0.32


def format_value(value: object) -> str:
    if pd.isna(value):
        return "–"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def load_results(config_name: str) -> pd.DataFrame:
    config_file = os.path.join(ROOT, "configs", config_name)
    with open(config_file, "rb") as f:
        config = tomllib.load(f)
    file_name = os.path.join(ROOT, config["root_output"], "results.xlsx")
    return pd.read_excel(file_name)


def text_width(fig: plt.Figure, s: str, weight: str) -> float:
    renderer = fig.canvas.get_renderer()
    text = fig.text(0, 0, s, fontsize=FONT_SIZE, fontweight=weight)
    width = text.get_window_extent(renderer).width / fig.dpi
    text.remove()
    return width


def column_widths(df: pd.DataFrame) -> list[float]:
    fig = plt.figure()
    widths = []
    for column in df.columns:
        header = text_width(fig, column, "bold")
        values = [text_width(fig, value, "normal") for value in df[column]]
        widths.append(max([header] + values) + 2 * PAD_INCH)
    plt.close(fig)
    return widths


def draw_table(df: pd.DataFrame, file_name: str) -> None:
    df = df.map(format_value)
    widths = column_widths(df)
    fig_width = sum(widths)
    col_widths = [w / fig_width for w in widths]
    fig_height = (len(df) + 1) * ROW_HEIGHT

    fig = plt.figure(figsize=(fig_width, fig_height))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")

    table = ax.table(
        cellText=df.values,
        colLabels=df.columns,
        colWidths=col_widths,
        cellLoc="left",
        colLoc="left",
        loc="center",
        bbox=[0, 0, 1, 1],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(FONT_SIZE)

    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor(EDGE)
        cell.PAD = PAD_INCH / widths[col]
        if row == 0:
            cell.set_facecolor(HEADER)
            cell.get_text().set_color("white")
            cell.get_text().set_fontweight("bold")
        elif row % 2 == 0:
            cell.set_facecolor(STRIPE)

    fig.savefig(file_name, dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print(f"Uloženo: {os.path.relpath(file_name, ROOT)}")


def results123() -> None:
    df = load_results("company123.toml")
    draw_table(df, os.path.join(IMAGES, "results123.png"))


def results456() -> None:
    df = load_results("company456.toml")
    columns = ["order", "customer", "material", "specimen", "yield_strength", "tensile_strength", "elongation", "source"]
    df = df[columns].copy()
    df["source"] = df["source"].map(os.path.basename)
    draw_table(df, os.path.join(IMAGES, "results456.png"))


if __name__ == "__main__":
    results123()
    results456()
