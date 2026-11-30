#!/usr/bin/env python3
"""csv-pii-scan: find likely personal data in CSV files (read-only, offline)."""
import argparse
import csv
import re
import sys

PATTERNS = {
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"),
    "ssn": re.compile(r"(?<!\d)(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}(?!\d)"),
    "card": re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)"),
    "phone": re.compile(
        r"(?<![\d])(?:\+?\d{1,3}[ .-]?)?(?:\(\d{3}\)|\d{3})[ .-]?\d{3}[ .-]?\d{4}(?!\d)"
    ),
    "ipv4": re.compile(
        r"(?<![\d.])(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?![\d.])"
    ),
}


def luhn_ok(digits):
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def mask(text, keep=2):
    if len(text) <= keep * 2:
        return "*" * len(text)
    return text[:keep] + "*" * (len(text) - keep * 2) + text[-keep:]


def scan_cell(value, kinds):
    """Return list of (kind, matched_text) found in one cell."""
    found = []
    card_spans = []
    for kind in kinds:
        for m in PATTERNS[kind].finditer(value):
            text = m.group(0)
            if kind == "card":
                digits = re.sub(r"\D", "", text)
                if not (13 <= len(digits) <= 19 and luhn_ok(digits)):
                    continue
                card_spans.append(m.span())
            elif kind == "phone":
                # Skip phone hits that overlap a card number or SSN already found.
                if any(s < m.end() and m.start() < e for s, e in card_spans):
                    continue
            found.append((kind, text))
    return found


def scan_file(path, args, kinds):
    stats = {}  # (column, kind) -> [count, examples]
    rows = 0
    with open(path, newline="", encoding=args.encoding, errors="replace") as fh:
        reader = csv.reader(fh, delimiter=args.delimiter)
        header = None
        for lineno, row in enumerate(reader, start=1):
            if header is None:
                if args.no_header:
                    header = [f"col{i + 1}" for i in range(len(row))]
                else:
                    header = [h.strip() or f"col{i + 1}" for i, h in enumerate(row)]
                    continue
            rows += 1
            for i, cell in enumerate(row):
                if not cell:
                    continue
                col = header[i] if i < len(header) else f"col{i + 1}"
                for kind, text in scan_cell(cell, kinds):
                    entry = stats.setdefault((col, kind), [0, []])
                    entry[0] += 1
                    if len(entry[1]) < args.examples:
                        shown = text if args.show else mask(text)
                        entry[1].append(f"line {lineno}: {shown}")
    return rows, stats


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Scan CSV files for likely personal data (PII). Reads files only; "
        "never modifies anything and never uses the network. Examples are masked "
        "unless --show is given. Matches are heuristic: expect some false positives.",
        epilog="Exit codes: 0 = done (or nothing found), 1 = findings and --fail given, "
        "2 = a file could not be read.\n"
        "Example: csv-pii-scan --kinds email,card --fail customers.csv",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("files", nargs="+", help="CSV file(s) to scan")
    p.add_argument("-d", "--delimiter", default=",", help="field delimiter (default: ,)")
    p.add_argument("-e", "--encoding", default="utf-8-sig", help="file encoding (default: utf-8-sig)")
    p.add_argument("--no-header", action="store_true", help="first row is data, not a header")
    p.add_argument(
        "--kinds",
        default=",".join(PATTERNS),
        help="comma-separated checks to run: " + ", ".join(PATTERNS) + " (default: all)",
    )
    p.add_argument("-n", "--examples", type=int, default=2, help="examples per column/kind (default: 2)")
    p.add_argument("--show", action="store_true", help="show unmasked examples (careful with output)")
    p.add_argument("--fail", action="store_true", help="exit 1 if any PII-like data is found")
    args = p.parse_args(argv)

    kinds = [k.strip() for k in args.kinds.split(",") if k.strip()]
    bad = [k for k in kinds if k not in PATTERNS]
    if bad:
        p.error("unknown kind(s): " + ", ".join(bad))
    if len(args.delimiter) != 1:
        p.error("--delimiter must be a single character")

    csv.field_size_limit(min(sys.maxsize, 2**31 - 1))
    any_found = False
    errors = False
    for path in args.files:
        try:
            rows, stats = scan_file(path, args, kinds)
        except (OSError, csv.Error) as exc:
            print(f"{path}: error: {exc}", file=sys.stderr)
            errors = True
            continue
        print(f"== {path} ({rows} data rows)")
        if not stats:
            print("   no PII-like data found")
            continue
        any_found = True
        for (col, kind), (count, examples) in sorted(stats.items()):
            print(f"   {col!r}: {kind} x{count}")
            for ex in examples:
                print(f"       {ex}")
    if errors:
        return 2
    return 1 if (any_found and args.fail) else 0


if __name__ == "__main__":
    sys.exit(main())
