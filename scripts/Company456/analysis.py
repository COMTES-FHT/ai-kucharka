import argparse
import os
import tomllib
from typing import Any

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font

from ai_kucharka.company456 import Company456Data

DEFAULT_CONFIG = "configs/company456.toml"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Join the Company456 orders with test results, show them and save them to Excel.")
    parser.add_argument("--config", default=DEFAULT_CONFIG, help=f"Path to the TOML config (default: {DEFAULT_CONFIG}).")
    return parser.parse_args()


def simplify(values: list[dict[str, Any]]) -> Any:
    values = [x["value"] for x in values]
    if len(values) == 0:
        return None
    if len(values) == 1:
        return values[0]
    return values


def load_results(root: str) -> pd.DataFrame:
    files = sorted(os.path.join(root, file) for file in os.listdir(root) if file.endswith(".json"))

    rows = []
    for file in files:
        data = Company456Data.load(file)
        order = {key: simplify(values) for key, values in data.info["order"].items()}
        for protocol in data.info["protocols"]:
            header = {key: value for key, value in protocol.items() if key not in ("results", "source")}
            header = {(f"protocol_{key}" if key in order else key): value for key, value in header.items()}
            for result in protocol["results"]:
                rows.append({"order": data.order_name, **order, **header, **result, "source": protocol["source"]})
    return pd.DataFrame(rows)


def save_excel(export: pd.DataFrame, file_name: str) -> None:
    # The source column contains links to the documents with full paths
    export.to_excel(file_name, index=False)

    workbook = load_workbook(file_name)
    sheet = workbook.active
    column = export.columns.get_loc("source") + 1
    for row in range(2, sheet.max_row + 1):
        cell = sheet.cell(row=row, column=column)
        cell.hyperlink = os.path.abspath(cell.value)
        cell.font = Font(color="0000FF", underline="single")
    workbook.save(file_name)


def main() -> None:
    args = parse_args()
    with open(args.config, "rb") as f:
        config = tomllib.load(f)
    root = config["root_output"]

    export = load_results(root)

    print(f"Počet zakázek: {export['order'].nunique()}")
    print(f"Počet vzorků: {len(export)}")

    print("\nChybějící hodnoty:")
    missing = export.isna().sum()
    print(missing[missing > 0])

    print()
    with pd.option_context("display.max_columns", None, "display.width", 250):
        print(export.drop(columns="source"))

    print("\nSouhrn podle materiálu:")
    summary = export.groupby("protocol_material")[["yield_strength", "tensile_strength", "elongation"]].agg(["count", "mean"])
    with pd.option_context("display.max_columns", None, "display.width", 250):
        print(summary.round(1))

    file_name = os.path.join(root, "results.xlsx")
    save_excel(export, file_name)
    print(f"\nTabulka uložena do {file_name}")


if __name__ == "__main__":
    main()
