"""Add vendor names to a CSV: python -m vendor_extractor.main transactions.csv"""
import argparse
import logging
from pathlib import Path

import pandas as pd

from vendor_extractor.csv_processing import add_vendor_column


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="CSV file with transactions")
    parser.add_argument("output", type=Path, nargs="?", help="default: <input>_with_vendors.csv, next to the input")
    parser.add_argument("--column", help="description column, if it isn't found automatically")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    output = args.output or args.input.with_name(f"{args.input.stem}_with_vendors.csv")
    if output.resolve() == args.input.resolve():
        parser.error("the output would overwrite the input file")
    try:
        result = add_vendor_column(pd.read_csv(args.input), args.column)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    result.to_csv(output, index=False)
    print(result.head(10).to_string(index=False))
    print(f"\nSaved {len(result)} rows to {output}")


if __name__ == "__main__":
    main()
