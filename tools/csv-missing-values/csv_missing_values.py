#!/usr/bin/env python3
"""
csv-missing-values: Report rows that contain missing (empty) values in specified columns.

Usage:
  csv-missing-values [options] file1.csv [file2.csv ...]
Options:
  -c, --columns COL1,COL2,...
        Comma‑separated list of column names to check for missing values.
        If omitted, all columns are checked.
  -i, --ignore-case
        Treat column names case‑insensitively.
  -e, --empty-values VAL1,VAL2,...
        Comma‑separated list of values considered empty (default: empty string).
  -v, --verbose
        Print a summary after processing.
  -h, --help
        Show this help message and exit.

The tool prints each row number (1‑based, excluding header) that has at least one missing value
in the selected columns, along with the column names that are missing.
"""

import argparse
import csv
import sys
from pathlib import Path

def parse_args():
    parser = argparse.ArgumentParser(
        description="Detect rows with missing values in specified columns of a CSV file.",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument("files", nargs="+", help="CSV file(s) to process")
    parser.add_argument(
        "-c", "--columns",
        help="Comma‑separated list of column names to check (default: all)",
    )
    parser.add_argument(
        "-i", "--ignore-case",
        action="store_true",
        help="Treat column names case‑insensitively",
    )
    parser.add_argument(
        "-e", "--empty-values",
        default="",
        help="Comma‑separated list of values considered empty (default: empty string)",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Print a summary after processing",
    )
    return parser.parse_args()

def read_csv(path, dialect="excel"):
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, dialect=dialect)
        rows = list(reader)
        header = reader.fieldnames
    return header, rows

def normalize_columns(header, columns, ignore_case):
    if columns is None:
        return header
    col_set = set(col.strip() for col in columns.split(","))
    if ignore_case:
        mapping = {h.lower(): h for h in header}
        return [mapping[c.lower()] for c in col_set if c.lower() in mapping]
    else:
        return [c for c in col_set if c in header]

def is_empty(value, empty_values):
    return value in empty_values

def process_file(path, cols_to_check, empty_values):
    header, rows = read_csv(path)
    missing = []
    for idx, row in enumerate(rows, start=1):
        miss_cols = [col for col in cols_to_check if is_empty(row.get(col, ""), empty_values)]
        if miss_cols:
            missing.append((idx, miss_cols))
    return header, missing

def main():
    args = parse_args()
    empty_values = set(v.strip() for v in args.empty_values.split(",")) if args.empty_values else {""}
    total_rows = 0
    total_missing = 0
    for file_path in args.files:
        path = Path(file_path)
        if not path.is_file():
            print(f"Error: {file_path} is not a file", file=sys.stderr)
            continue
        header, missing = process_file(path, normalize_columns(header, args.columns, args.ignore_case), empty_values)
        if missing:
            print(f"\n{path}:")
            for row_num, cols in missing:
                cols_str = ", ".join(cols)
                print(f"  Row {row_num}: missing in {cols_str}")
        else:
            print(f"\n{path}: No missing values found.")
        total_rows += len(missing)
        total_missing += len(missing)
    if args.verbose:
        print("\n=== Summary ===")
        print(f"Processed {len(args.files)} file(s)")
        print(f"Rows with missing values: {total_missing}")

if __name__ == "__main__":
    main()
