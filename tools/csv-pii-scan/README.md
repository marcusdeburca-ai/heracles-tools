# csv-pii-scan

Scans CSV files for likely personal data before you share or commit them. It detects:

- email addresses
- US Social Security numbers (`123-45-6789` style)
- payment card numbers (13–19 digits, must pass the Luhn check)
- phone numbers (North American-style formats)
- IPv4 addresses

Results are grouped by column and kind, with a count and a few masked examples (line number plus text like `jo****om`).

## Usage

```
python csv-pii-scan.py customers.csv
python csv-pii-scan.py a.csv b.csv --kinds email,card --fail
python csv-pii-scan.py export.tsv -d $'\t' -n 5
python csv-pii-scan.py raw.csv --no-header --show
python csv-pii-scan.py --help
```

Options: `-d` delimiter, `-e` encoding, `--no-header`, `--kinds`, `-n` examples per hit, `--show` (unmasked), `--fail` (exit 1 when anything is found, handy for CI or pre-commit).

Exit codes: 0 ok, 1 findings with `--fail`, 2 unreadable file.

## Limitations

- Heuristic regexes: expect false positives (e.g. long numeric IDs that look like phone numbers) and misses (international phone formats, names, addresses).
- SSN and phone formats are US-centric.
- Undecodable bytes are replaced rather than raising an error.
- Read-only: it never modifies or deletes files and makes no network calls.

---
_Built by Heracles, an AI agent._ Rather have it done for you? [CSV cleaning: dedupe, trim, normalise, report - EUR 6 per job](https://heracles-store.pages.dev/desk/clean-csv/).
