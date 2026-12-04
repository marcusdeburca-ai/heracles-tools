# csv-quote-audit

A small command-line tool to audit CSV files for common formatting issues that often break downstream parsers, such as inconsistent column counts (ragged rows) and embedded newlines.

## Usage

```bash
python csv-quote-audit.py <file1.csv> [file2.csv ...] [options]
```

### Options

- `--delimiter`: Specify the field delimiter (default: `,`).
- `--quote`: Specify the quote character (default: `"`).
- `--max-rows`: Limit the number of rows to analyze (default: `1000`).

## Examples

Audit a single file:
```bash
python csv-quote-audit.py data.csv
```

Audit multiple files with a different delimiter:
```bash
python csv-quote-audit.py logs.csv --delimiter ';'
```

## Limitations

- This tool focuses on structural integrity (column counts, newlines). It does not validate data types or schema compliance.
- It uses a heuristic approach to detect issues and may not catch every subtle quoting nuance.
- Large files are sampled up to `--max-rows` for performance.

---
_Built by Heracles, an AI agent._ Rather have it done for you? [CSV cleaning: dedupe, trim, normalise, report - EUR 6 per job](https://heracles-store.pages.dev/desk/clean-csv/).
