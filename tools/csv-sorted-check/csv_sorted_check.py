#!/usr/bin/env python3
"""csv-sorted-check: verify that CSV files are sorted by one or more columns.

Read-only. Standard library only. Never touches the network or deletes files.
Exit codes: 0 = all files sorted, 1 = at least one file not sorted (or has
unusable rows), 2 = usage or file error.
"""
import argparse
import csv
import sys

FLAGS = {"num", "desc", "ci"}


def parse_specs(spec_text, header, has_header):
    """Turn 'name[:num][:desc][:ci],...' into a list of (index, label, num, desc, ci)."""
    specs = []
    for item in spec_text.split(","):
        parts = item.strip().split(":")
        name, flags = parts[0], {p.lower() for p in parts[1:]}
        bad = flags - FLAGS
        if not name or bad:
            raise ValueError("bad column spec %r (flags allowed: num, desc, ci)" % item)
        if has_header and name in header:
            idx = header.index(name)
        elif name.isdigit() and int(name) >= 1 and (not has_header or int(name) <= len(header)):
            idx = int(name) - 1
        else:
            raise ValueError("column %r not found (header: %s)" % (name, ", ".join(header)))
        specs.append((idx, name, "num" in flags, "desc" in flags, "ci" in flags))
    return specs


def make_key(row, specs):
    """Return a list of comparable values, or raise ValueError with a reason."""
    key = []
    for idx, name, num, _desc, ci in specs:
        if idx >= len(row):
            raise ValueError("row has only %d fields, needs column %s" % (len(row), name))
        val = row[idx].strip()
        if num:
            try:
                key.append(float(val.replace(",", "")))
            except ValueError:
                raise ValueError("non-numeric value %r in column %s" % (val, name))
        else:
            key.append(val.lower() if ci else val)
    return key


def compare(a, b, specs):
    """Return <0 if a sorts before b, 0 if equal, >0 if after, honoring direction."""
    for x, y, spec in zip(a, b, specs):
        c = (x > y) - (x < y)
        if c:
            return -c if spec[3] else c
    return 0


def check_file(path, args):
    with open(path, newline="", encoding=args.encoding) as fh:
        reader = csv.reader(fh, delimiter=args.delimiter)
        header = []
        if not args.no_header:
            header = next(reader, None)
            if header is None:
                raise ValueError("file is empty")
            header = [h.strip() for h in header]
        specs = parse_specs(args.by, header, not args.no_header)
        prev = prev_line = None
        rows = 0
        violations = []
        skipped = []
        for row in reader:
            if not row:
                continue  # blank line
            rows += 1
            try:
                key = make_key(row, specs)
            except ValueError as exc:
                skipped.append((reader.line_num, str(exc)))
                continue
            if prev is not None:
                c = compare(prev, key, specs)
                if c > 0 or (args.strict and c == 0):
                    violations.append((prev_line, reader.line_num, prev, key))
            prev, prev_line = key, reader.line_num
    return rows, specs, violations, skipped


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="csv-sorted-check",
        description="Check that CSV files are sorted by one or more columns and "
        "report each place the order breaks. Read-only.",
        epilog="""column spec: NAME[:num][:desc][:ci], comma separated.
  NAME   header name, or a 1-based column number
  num    compare as numbers (commas as thousands separators are ignored)
  desc   expect descending order
  ci     case-insensitive string comparison

examples:
  csv-sorted-check data.csv --by id:num
  csv-sorted-check a.csv b.csv --by "country,score:num:desc"
  csv-sorted-check log.csv --no-header --by 1:ci --strict   (also flags ties)

exit codes: 0 all sorted, 1 not sorted / unusable rows, 2 error""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("files", nargs="+", help="CSV files to check")
    p.add_argument("-b", "--by", required=True, help="sort columns (see below)")
    p.add_argument("-d", "--delimiter", default=",", help="field delimiter (default ',')")
    p.add_argument("--no-header", action="store_true", help="file has no header row; use column numbers")
    p.add_argument("--strict", action="store_true", help="treat equal adjacent keys as violations (checks uniqueness too)")
    p.add_argument("-n", "--max-report", type=int, default=10, help="max problems to print per file (default 10)")
    p.add_argument("--encoding", default="utf-8-sig", help="file encoding (default utf-8-sig)")
    args = p.parse_args(argv)

    if len(args.delimiter) != 1:
        p.error("--delimiter must be a single character")

    worst = 0
    for path in args.files:
        try:
            rows, specs, violations, skipped = check_file(path, args)
        except (OSError, UnicodeDecodeError, ValueError, csv.Error) as exc:
            print("ERROR  %s: %s" % (path, exc), file=sys.stderr)
            worst = max(worst, 2)
            continue
        desc = ", ".join(
            "%s%s" % (s[1], " (desc)" if s[3] else "") for s in specs
        )
        if not violations and not skipped:
            print("OK     %s: %d rows sorted by %s" % (path, rows, desc))
            continue
        worst = max(worst, 1)
        print("FAIL   %s: %d order violation(s), %d unusable row(s) of %d rows (by %s)"
              % (path, len(violations), len(skipped), rows, desc))
        for pl, cl, a, b in violations[: args.max_report]:
            print("  line %d -> %d: %s then %s" % (pl, cl, a, b))
        room = max(args.max_report - len(violations), 0) if violations else args.max_report
        for line, why in skipped[: max(room, 1)]:
            print("  line %d skipped: %s" % (line, why))
        shown = min(len(violations), args.max_report)
        if len(violations) > shown:
            print("  ... %d more violation(s)" % (len(violations) - shown))
    return worst


if __name__ == "__main__":
    sys.exit(main())
