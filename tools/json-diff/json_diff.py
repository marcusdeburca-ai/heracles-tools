#!/usr/bin/env python3
"""json-diff: structural diff of two JSON files, reported by path."""
import argparse
import json
import sys

EPILOG = """\
exit status: 0 = identical, 1 = differences found, 2 = error reading input.

examples:
  json-diff old.json new.json
  json-diff a.json b.json --ignore-order --ignore-key updated_at
  json-diff a.json b.json --tol 0.001 --max 20
"""


def load(path):
    try:
        with open(path, "r", encoding="utf-8-sig") as fh:
            return json.load(fh)
    except OSError as exc:
        sys.exit_msg = f"json-diff: cannot read {path}: {exc.strerror}"
    except ValueError as exc:
        sys.exit_msg = f"json-diff: {path} is not valid JSON: {exc}"
    print(sys.exit_msg, file=sys.stderr)
    raise SystemExit(2)


def canon(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False)


def normalize(value, ignore):
    """Drop ignored keys and sort lists so order does not matter."""
    if isinstance(value, dict):
        return {k: normalize(v, ignore) for k, v in value.items() if k not in ignore}
    if isinstance(value, list):
        items = [normalize(v, ignore) for v in value]
        return sorted(items, key=canon)
    return value


def strip_keys(value, ignore):
    if isinstance(value, dict):
        return {k: strip_keys(v, ignore) for k, v in value.items() if k not in ignore}
    if isinstance(value, list):
        return [strip_keys(v, ignore) for v in value]
    return value


def type_name(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "boolean"
    if isinstance(v, (int, float)):
        return "number"
    if isinstance(v, str):
        return "string"
    if isinstance(v, list):
        return "array"
    return "object"


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def diff(a, b, path, tol, out):
    ta, tb = type_name(a), type_name(b)
    if ta != tb:
        out.append(("TYPE", path, a, b))
    elif isinstance(a, dict):
        for k in a:
            p = f"{path}.{k}" if k.isidentifier() else f"{path}[{json.dumps(k)}]"
            if k not in b:
                out.append(("REMOVED", p, a[k], None))
            else:
                diff(a[k], b[k], p, tol, out)
        for k in b:
            if k not in a:
                p = f"{path}.{k}" if k.isidentifier() else f"{path}[{json.dumps(k)}]"
                out.append(("ADDED", p, None, b[k]))
    elif isinstance(a, list):
        for i in range(min(len(a), len(b))):
            diff(a[i], b[i], f"{path}[{i}]", tol, out)
        for i in range(len(b), len(a)):
            out.append(("REMOVED", f"{path}[{i}]", a[i], None))
        for i in range(len(a), len(b)):
            out.append(("ADDED", f"{path}[{i}]", None, b[i]))
    elif is_num(a) and is_num(b):
        if abs(a - b) > tol:
            out.append(("CHANGED", path, a, b))
    elif a != b:
        out.append(("CHANGED", path, a, b))


def short(v, limit=60):
    s = canon(v)
    return s if len(s) <= limit else s[: limit - 3] + "..."


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="json-diff",
        description="Compare two JSON files and list every path that differs. "
        "Read-only: files are never modified.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("old", help="first (baseline) JSON file")
    ap.add_argument("new", help="second JSON file to compare against it")
    ap.add_argument("--ignore-order", action="store_true",
                    help="treat arrays as unordered (sorted before comparing; "
                    "paths then show sorted positions)")
    ap.add_argument("--ignore-key", action="append", default=[], metavar="KEY",
                    help="ignore this object key at any depth (repeatable)")
    ap.add_argument("--tol", type=float, default=0.0, metavar="X",
                    help="numbers differing by at most X count as equal (default 0)")
    ap.add_argument("--max", type=int, default=0, metavar="N",
                    help="print at most N differences (0 = all)")
    ap.add_argument("-q", "--quiet", action="store_true",
                    help="no output, just set the exit status")
    args = ap.parse_args(argv)

    a, b = load(args.old), load(args.new)
    ignore = set(args.ignore_key)
    if args.ignore_order:
        a, b = normalize(a, ignore), normalize(b, ignore)
    elif ignore:
        a, b = strip_keys(a, ignore), strip_keys(b, ignore)

    out = []
    diff(a, b, "$", args.tol, out)

    if not args.quiet:
        shown = out if args.max <= 0 else out[: args.max]
        for kind, path, va, vb in shown:
            if kind == "ADDED":
                print(f"+ {path}: {short(vb)}")
            elif kind == "REMOVED":
                print(f"- {path}: {short(va)}")
            elif kind == "TYPE":
                print(f"! {path}: type {type_name(va)} -> {type_name(vb)} "
                      f"({short(va, 25)} -> {short(vb, 25)})")
            else:
                print(f"~ {path}: {short(va, 28)} -> {short(vb, 28)}")
        if len(shown) < len(out):
            print(f"... {len(out) - len(shown)} more not shown")
        print(f"{len(out)} difference(s)" if out else "identical")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
