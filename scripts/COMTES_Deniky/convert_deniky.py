import argparse
import io
import os
import sys
from typing import cast

from tqdm import tqdm

from ai_kucharka import close_logger, filter_warnings, get_logger
from ai_kucharka.comtes import DenikyData


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract print logs (deníky).")
    parser.add_argument("--root-input", default="data/Deniky")
    parser.add_argument("--root-output", default="results/Deniky")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("orders", nargs="*", help="Orders to process (default: all orders in root_input).")
    return parser.parse_args()


args = parse_args()
stdout = cast(io.TextIOWrapper, sys.stdout)
stdout.reconfigure(encoding="utf-8")

filter_warnings()
logger = get_logger()
os.makedirs(args.root_output, exist_ok=True)
order_names = args.orders if args.orders else sorted(x for x in os.listdir(args.root_input) if os.path.isdir(f"{args.root_input}/{x}"))

for order_name in tqdm(order_names):
    result_name = f"{args.root_output}/{order_name}.json"
    if os.path.exists(result_name) and not args.overwrite:
        continue
    data = DenikyData(f"{args.root_input}/{order_name}", order_name, logger)
    data.extract_files()
    data.extract_information()
    data.save(result_name)
    data.close_files()
close_logger()
