import argparse
import os
import tomllib
from typing import Any

import pandas as pd

from ai_kucharka.company123 import Company123Data

DEFAULT_CONFIG = "configs/company123.toml"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Show the Company123 results in a table and save it to Excel.")
    parser.add_argument("--config", default=DEFAULT_CONFIG, help=f"Path to the TOML config (default: {DEFAULT_CONFIG}).")
    return parser.parse_args()


def simplify(values: list[Any]) -> Any:
    if len(values) == 0:
        return None
    if len(values) == 1:
        return values[0]
    return values


def main() -> None:
    args = parse_args()
    with open(args.config, "rb") as f:
        config = tomllib.load(f)
    root = config["root_output"]

    files = sorted(os.path.join(root, file) for file in os.listdir(root) if file.endswith(".json"))

    rows = []
    for file in files:
        data = Company123Data.load(file)
        result = {attribute: simplify([x["value"] for x in values]) for attribute, values in data.info.items()}
        rows.append({"Zakázka": data.order_name, **result})

    export = pd.DataFrame(rows)

    print(f"Nalezeno souborů: {len(files)}")
    print(f"Počet zakázek: {export['Zakázka'].nunique()}")
    print(f"Počet řádků: {len(export)}")
    print(f"Počet sloupců: {len(export.columns)}")

    print("\nChybějící hodnoty:")
    print(export.isna().sum())

    print()
    with pd.option_context("display.max_columns", None, "display.width", 250):
        print(export)

    file_name = os.path.join(root, "results.xlsx")
    export_excel = export.map(lambda x: ", ".join(x) if isinstance(x, list) else x)
    export_excel.to_excel(file_name, index=False)
    print(f"\nTabulka uložena do {file_name}")


if __name__ == "__main__":
    main()
