#!/usr/bin/env python3
"""
json-leaf-count: Recursively counts leaf nodes in a JSON document.
"""

import argparse
import json
import sys
from collections import Counter


def count_leaves(data, path=""):
    """
    Recursively traverse JSON data and count leaf nodes.
    Returns a Counter of leaf types and the total count.
    """
    counter = Counter()
    
    def traverse(obj, current_path):
        if isinstance(obj, dict):
            if not obj:
                counter[("empty_dict", current_path)] += 1
            else:
                for key, value in obj.items():
                    new_path = f"{current_path}.{key}" if current_path else key
                    traverse(value, new_path)
        elif isinstance(obj, list):
            if not obj:
                counter[("empty_list", current_path)] += 1
            else:
                for i, item in enumerate(obj):
                    new_path = f"{current_path}[{i}]"
                    traverse(item, new_path)
        else:
            # Leaf node
            type_name = type(obj).__name__
            counter[("leaf", type_name)] += 1
            if obj is None:
                counter[("leaf", "null")] += 1
            elif isinstance(obj, bool):
                counter[("leaf", "bool")] += 1
            elif isinstance(obj, (int, float)):
                counter[("leaf", "number")] += 1
            elif isinstance(obj, str):
                counter[("leaf", "string")] += 1
            else:
                counter[("leaf", "unknown")] += 1
    
    traverse(data, path)
    return counter


def main():
    parser = argparse.ArgumentParser(
        description="Count leaf nodes in a JSON document.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  json-leaf-count data.json
  json-leaf-count data.json --verbose
  json-leaf-count data.json --type string
        """
    )
    parser.add_argument(
        "files",
        nargs="+",
        help="One or more JSON files to analyze"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show detailed breakdown by type"
    )
    parser.add_argument(
        "--type",
        choices=["string", "number", "bool", "null", "unknown"],
        help="Only count leaves of this specific type"
    )
    
    args = parser.parse_args()
    
    total_counter = Counter()
    errors = 0
    
    for file_path in args.files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            counter = count_leaves(data)
            
            if args.type:
                # Filter to only the specified type
                filtered = Counter()
                for key, count in counter.items():
                    if key[0] == "leaf" and key[1] == args.type:
                        filtered[key] = count
                total_counter.update(filtered)
            else:
                total_counter.update(counter)
                
        except json.JSONDecodeError as e:
            print(f"Error: {file_path}: Invalid JSON - {e}", file=sys.stderr)
            errors += 1
        except FileNotFoundError:
            print(f"Error: {file_path}: File not found", file=sys.stderr)
            errors += 1
        except Exception as e:
            print(f"Error: {file_path}: {e}", file=sys.stderr)
            errors += 1
    
    if errors > 0:
        sys.exit(1)
    
    # Calculate total leaves
    leaf_total = sum(count for key, count in total_counter.items() if key[0] == "leaf")
    
    if args.verbose:
        print("Leaf node breakdown:")
        for key, count in sorted(total_counter.items()):
            if key[0] == "leaf":
                print(f"  {key[1]}: {count}")
        empty_dicts = sum(count for key, count in total_counter.items() if key[0] == "empty_dict")
        empty_lists = sum(count for key, count in total_counter.items() if key[0] == "empty_list")
        if empty_dicts > 0:
            print(f"  Empty dicts: {empty_dicts}")
        if empty_lists > 0:
            print(f"  Empty lists: {empty_lists}")
    else:
        if args.type:
            print(f"Total {args.type} leaves: {leaf_total}")
        else:
            print(f"Total leaf nodes: {leaf_total}")
    
    sys.exit(0)


if __name__ == "__main__":
    main()
