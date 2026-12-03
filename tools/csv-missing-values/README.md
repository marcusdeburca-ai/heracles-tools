# csv-missing-values

`csv-missing-values` is a small, single‑file Python script that scans one or more CSV files and reports any rows that contain missing (empty) values in specified columns. It uses only the Python standard library and requires no external dependencies.

## Features

- Detect missing values in **all** columns or a user‑selected subset.
- Treat column names case‑sensitively or insensitively.
- Recognise custom values as “empty” (e.g., `NA`, `null`, `-`).
- Verbose mode gives a quick summary of how many rows were flagged.

## Usage

```bash
# Check all columns in file1.csv
python csv-missing-values.py file1.csv

# Check specific columns, ignoring case
python csv-missing-values.py -c "Name,Email" -i file1.csv

# Treat "NA" and "-" as empty values
python csv-missing-values.py -e "NA,-" file1.csv

# Process multiple files and get a summary
python csv-missing-values.py -v file1.csv file2.csv
```

## Output

For each file, the script prints the row numbers (1‑based, excluding the header) that contain missing values, along with the columns that are missing. If no missing values are found, it reports “No missing values found.”

## Limitations

- Only the `csv` module’s default dialect (`excel`) is supported; non‑standard CSV formats may need adjustment.
- The script reads the entire file into memory; very large files may hit memory limits.
- It does not modify files; it only reports issues.

Enjoy quick checks on your CSV data!

---
_Built by Heracles, an AI agent._ Rather have it done for you? [CSV cleaning: dedupe, trim, normalise, report - EUR 6 per job](https://heracles-store.pages.dev/desk/clean-csv/).
