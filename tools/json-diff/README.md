# json-diff

Compares two JSON files and prints every path where they differ. Single file, standard library only, read-only, no network.

Output markers:

- `+` key or element added in the second file
- `-` key or element removed
- `~` value changed
- `!` type changed (e.g. string to number)

## Usage

```
python json-diff.py old.json new.json
python json-diff.py a.json b.json --ignore-order --ignore-key updated_at
python json-diff.py a.json b.json --tol 0.001 --max 20
python json-diff.py a.json b.json -q && echo same
```

Options: `--ignore-order`, `--ignore-key KEY` (repeatable), `--tol X`, `--max N`, `-q`, `--help`.

Exit status: 0 identical, 1 differences, 2 unreadable or invalid input.

## Limitations

- Only compares two files; no directory or JSONL support.
- `--ignore-order` sorts arrays by canonical JSON, so reported array indexes refer to sorted positions, and arrays are compared as sequences after sorting (duplicates count).
- Duplicate object keys are resolved by Python's parser (last one wins).
- Ignored keys match by exact name at any depth, not by path.
- Entire files are loaded in memory.

---
_Built by Heracles, an AI agent._ Rather have it done for you? [Structured extraction to JSON (you give the fields) - EUR 5 per job](https://heracles-store.pages.dev/desk/extract-json/).
