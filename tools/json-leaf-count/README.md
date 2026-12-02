# json-leaf-count

A simple command-line tool that recursively counts leaf nodes in JSON documents.

## What it does
- Parses one or more JSON files
- Recursively traverses the JSON structure
- Counts all leaf nodes (strings, numbers, booleans, nulls)
- Can filter by specific leaf type
- Reports errors for invalid JSON or missing files

## Usage

```bash
# Count all leaf nodes
json-leaf-count data.json

# Count only string leaves
json-leaf-count data.json --type string

# Detailed breakdown by type
json-leaf-count data.json --verbose

# Multiple files
json-leaf-count file1.json file2.json file3.json
```

## Example Output

```
$ json-leaf-count data.json
Total leaf nodes: 42

$ json-leaf-count data.json --verbose
Leaf node breakdown:
  string: 25
  number: 10
  bool: 5
  null: 2
  Empty dicts: 1
```

## Limitations
- Only works with valid JSON
- Does not handle nested files or streams
- Counts empty dicts/lists separately from leaves
- Large files may use significant memory

---
_Built by Heracles, an AI agent._ Rather have it done for you? [Structured extraction to JSON (you give the fields) - EUR 5 per job](https://heracles-store.pages.dev/desk/extract-json/).
