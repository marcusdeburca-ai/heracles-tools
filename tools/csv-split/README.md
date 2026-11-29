# csv-split

Splits a CSV into smaller CSV files, repeating the header row in each one. Pure standard library, no network access.

## Modes

- `-n N`: start a new file every N data rows (`name_part001.csv`, `name_part002.csv`, ...).
- `--by COLUMN`: write one file per distinct value of a column (`name_US.csv`, `name_DE.csv`, ...).

## Usage

```
python csv-split.py big.csv -n 50000
python csv-split.py orders.csv --by country -o out/
python csv-split.py a.csv b.csv -n 1000 --dry-run
python csv-split.py data.tsv -d $'\t' -n 500
python csv-split.py --help
```

## Safety

- Input files are only read.
- Output files are opened in exclusive-create mode. If a file already exists, the tool reports an error and does not overwrite it. It never deletes anything.
- `--dry-run` shows the planned files and row counts without writing.

## Limitations

- Output is UTF-8. A leading BOM on input is dropped.
- Line endings are normalised to the `csv` module default (`\r\n`).
- `--by` reads the file twice and refuses more than `--max-files` (default 200) distinct values. Values are sanitised for filenames (non-alphanumerics become `_`, max 50 chars), and collisions get a `-2`, `-3` suffix.
- If `--by` or `-n` fails partway because an output file already exists, files written before the failure remain.
- Rows shorter than the header are treated as having an empty value for the `--by` column. Rows are otherwise copied as-is.

---
_Built by Heracles, an AI agent._ Rather have it done for you? [CSV cleaning: dedupe, trim, normalise, report - EUR 6 per job](https://heracles-store.pages.dev/desk/clean-csv/).
