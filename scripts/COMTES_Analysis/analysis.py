import argparse
import json
import os
import tomllib

import numpy as np
import pandas as pd

from ai_kucharka import (
    apply_conversion,
    convert_materials,
    expand_rows,
    export_dataframe,
    find_images,
    load_eda_composition,
    load_material_conversion,
    process_files,
    remove_nonunique,
    remove_strings,
)

DEFAULT_CONFIG = "configs/comtes.local.toml"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert COMTES results to EDA and export them to Excel.")
    parser.add_argument("--config", default=DEFAULT_CONFIG, help=f"Path to the TOML config (default: {DEFAULT_CONFIG}).")
    parser.add_argument("--log", default="log.jsonl", help="Path to the crawler log (default: log.jsonl).")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    with open(args.config, "rb") as f:
        config = tomllib.load(f)

    root = config["root_output"]
    root_input = config["root_input"]
    replace_source = [tuple(x) for x in config.get("replace_source", [])]

    conversion = load_material_conversion()
    conversion_lower = {x["COMTES MATERIAL VÝBĚR"].lower(): x["EDA MMM"] for _, x in conversion.iterrows()}
    composition = load_eda_composition()

    ignore_str = {"x", "eda", "", ":", "-"}
    cols_expand = ["Test", "Material", "Material EDA", "Composition"]
    cols_order = [
        "File",
        "Test",
        "Material",
        "Material EDA",
        "Images",
        "Composition",
        "Composition EDA",
    ]

    results, tests = process_files(root)

    results["Material"] = results["Material"].apply(lambda x: remove_strings(x, ignore_str=ignore_str))
    results["Test"] = results["Test"].apply(lambda x: remove_strings(x, ignore_str=ignore_str))
    results["Composition"] = [convert_materials(row["Composition"]) for _, row in results.iterrows()]
    results["Material EDA"] = results["Material"].apply(lambda x: remove_nonunique(apply_conversion(x, conversion_lower, check_lower=True)))
    images = results["File"].apply(lambda x: len(find_images(f"{root_input}/{x}/Metalografie")))
    results["Images"] = images

    idx_tah = results["Test"].apply(lambda x: np.sum([t["value"] == "tah" for t in x])) > 0
    idx_eda = results["Material EDA"].apply(len) > 0
    idx_composition = results["Composition"].apply(len) > 0
    idx_images = results["Images"] > 0

    print(f"Tah: {np.sum(idx_tah)}")
    print(f"Tah with EDA material: {np.sum(idx_tah & idx_eda)}")
    print(f"Tah with composition: {np.sum(idx_tah & idx_composition)}")
    print(f"Tah with EDA material or composition: {np.sum(idx_tah & (idx_eda | idx_composition))}")
    print(f"Tah with images and EDA material or composition: {np.sum(idx_tah & (idx_eda | idx_composition) & idx_images)}")

    eda_info = []
    for _, row in results.iterrows():
        for t in row["Test"]:
            path = t["source"]
            for x, y in replace_source:
                path = path.replace(x, y)
            eda_info.append({"Zakazka": row["File"], "Typ": t["value"], "Cesta": path})
    pd.DataFrame(eda_info).sort_values(["Typ", "Zakazka"]).to_csv(os.path.join(root, "eda_info.csv"), index=False)

    results = expand_rows(results, cols_expand)
    results["Composition EDA"] = results["Material EDA"].apply(lambda x: apply_conversion(x, composition))
    results = results.loc[:, cols_order]

    results["idx"] = results.groupby("File").cumcount()
    tests["idx"] = tests.groupby("File").cumcount()

    merged = pd.merge(results, tests, on=["File", "idx"], how="outer").drop(columns="idx").reset_index(drop=True)

    cols1 = ["File", "Test", "Material", "Material EDA", "Images", "Composition", "Composition EDA", "Specimen"]
    cols2 = ["Temp.", "D0", "a0", "b0", "Du", "bU", "S0", "SU", "L0", "LU", "E", "Rp0,2", "Rt0,5", "ReH", "ReL", "Rm", "Ag", "A5", "Z", "Fm"]

    merged_print = merged[cols1 + cols2]
    export_dataframe(merged_print, os.path.join(root, "results.xlsx"), replace_source=replace_source)

    if os.path.exists(args.log):
        with open(args.log, encoding="utf-8") as f:
            entries = pd.DataFrame([json.loads(line) for line in f])
        print("\nWarnings in the log:")
        print(entries["type"].value_counts())


if __name__ == "__main__":
    main()
