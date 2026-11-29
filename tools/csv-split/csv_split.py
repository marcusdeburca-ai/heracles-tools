#!/usr/bin/env python3
"""csv-split: split big CSV files into smaller ones, header repeated in each."""
import argparse
import csv
import math
import os
import re
import sys
from collections import Counter

EPILOG = """examples:
  csv-split big.csv -n 50000                 big_part001.csv, big_part002.csv, ...
  csv-split orders.csv --by country -o out   out/orders_US.csv, out/orders_DE.csv, ...
  csv-split a.csv b.csv -n 1000 --dry-run    show what would be written

Existing files are never overwritten or deleted; if an output file already
exists the tool stops with an error. Input files are only read.
"""


def safe_name(value):
    s = re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("._")[:50]
    return s or "blank"


def open_new(path, delimiter):
    fh = open(path, "x", newline="", encoding="utf-8")
    return fh, csv.writer(fh, delimiter=delimiter)


def open_input(path):
    return open(path, newline="", encoding="utf-8-sig")


def split_rows(path, args, stem):
    results = []
    with open_input(path) as f:
        reader = csv.reader(f, delimiter=args.delimiter)
        header = next(reader, None)
        if header is None:
            raise ValueError("file is empty")
        if args.dry_run:
            total = sum(1 for _ in reader)
            parts = max(1, math.ceil(total / args.rows))
            for i in range(parts):
                n = min(args.rows, total - i * args.rows) if total else 0
                results.append((f"{stem}_part{i + 1:03d}.csv", n))
            return results
        fh = writer = None
        count = part = 0
        name = None
        try:
            for row in reader:
                if fh is None or count >= args.rows:
                    if fh:
                        fh.close()
                        results.append((name, count))
                    part += 1
                    name = f"{stem}_part{part:03d}.csv"
                    fh, writer = open_new(os.path.join(args.outdir, name), args.delimiter)
                    writer.writerow(header)
                    count = 0
                writer.writerow(row)
                count += 1
            if fh is None:  # header only: still emit one file with the header
                name = f"{stem}_part001.csv"
                fh, writer = open_new(os.path.join(args.outdir, name), args.delimiter)
                writer.writerow(header)
        finally:
            if fh:
                fh.close()
                results.append((name, count))
    return results


def split_by(path, args, stem):
    with open_input(path) as f:
        reader = csv.reader(f, delimiter=args.delimiter)
        header = next(reader, None)
        if header is None:
            raise ValueError("file is empty")
        if args.by not in header:
            raise ValueError(f"column {args.by!r} not found; columns: {', '.join(header)}")
        idx = header.index(args.by)
        counts = Counter(r[idx] if idx < len(r) else "" for r in reader)
    if len(counts) > args.max_files:
        raise ValueError(f"{len(counts)} distinct values in {args.by!r} exceeds "
                         f"--max-files {args.max_files}")
    names, used = {}, set()
    for value in counts:
        base = f"{stem}_{safe_name(value)}"
        name, k = base, 2
        while name.lower() in used:  # sanitising can make names collide
            name, k = f"{base}-{k}", k + 1
        used.add(name.lower())
        names[value] = name + ".csv"
    if args.dry_run:
        return [(names[v], n) for v, n in counts.items()]
    handles = {}
    try:
        for value, name in names.items():
            fh, w = open_new(os.path.join(args.outdir, name), args.delimiter)
            handles[value] = (fh, w)
            w.writerow(header)
        with open_input(path) as f:
            reader = csv.reader(f, delimiter=args.delimiter)
            next(reader)
            for row in reader:
                handles[row[idx] if idx < len(row) else ""][1].writerow(row)
    finally:
        for fh, _ in handles.values():
            fh.close()
    return [(names[v], n) for v, n in counts.items()]


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="csv-split",
        description="Split CSV files into smaller CSVs, either every N rows or "
                    "one file per distinct value of a column. The header row is "
                    "repeated in every output file.",
        epilog=EPILOG, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+", help="input CSV file(s)")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("-n", "--rows", type=int, help="data rows per output file")
    g.add_argument("--by", metavar="COLUMN", help="split by distinct values of this column")
    p.add_argument("-o", "--outdir", default=".", help="output directory (created if missing; default: .)")
    p.add_argument("-d", "--delimiter", default=",", help="field delimiter (default: ,)")
    p.add_argument("--max-files", type=int, default=200,
                   help="with --by, refuse to create more than this many files (default: 200)")
    p.add_argument("--dry-run", action="store_true", help="show planned output without writing")
    args = p.parse_args(argv)

    if args.rows is not None and args.rows < 1:
        p.error("--rows must be at least 1")
    if len(args.delimiter) != 1:
        p.error("--delimiter must be a single character")
    if not args.dry_run:
        os.makedirs(args.outdir, exist_ok=True)

    status = 0
    for path in args.files:
        stem = os.path.splitext(os.path.basename(path))[0]
        try:
            fn = split_rows if args.rows else split_by
            results = fn(path, args, stem)
        except FileExistsError as e:
            print(f"{path}: refusing to overwrite existing file {e.filename}", file=sys.stderr)
            status = 1
            continue
        except (OSError, ValueError, csv.Error, UnicodeDecodeError) as e:
            print(f"{path}: {e}", file=sys.stderr)
            status = 1
            continue
        verb = "would write" if args.dry_run else "wrote"
        for name, n in results:
            print(f"{path}: {verb} {os.path.join(args.outdir, name)} ({n} rows)")
    return status


if __name__ == "__main__":
    sys.exit(main())
