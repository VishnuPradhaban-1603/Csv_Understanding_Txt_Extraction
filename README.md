# Vendor Name Extractor

Turn messy card transaction descriptions into clean vendor names, ready for
account reconciliation.

| Description | Vendor |
|---|---|
| `TST* SAMS GRILL & SESAN FRANCISCO       CA` | SAMS GRILL & SEAFOOD |
| `AMZN Mktp US*U88QF0NH3 AM AMZN.COM/BILLWA` | AMAZON |
| `SQ *BLUE BOTTLE COFFEE SAN FRANCISCO CA` | BLUE BOTTLE COFFEE |
| `TRADER JOES 552 NEW YORK NY` | TRADER JOES |

It reads a CSV and writes a new one with a `Vendor` column next to the
description. It runs entirely on your computer, so no data is sent anywhere.

## Setup

Needs Python 3.9 or newer. Run these from the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

Try the example file:

```bash
python -m vendor_extractor.main examples/transactions.csv
```

This creates `examples/transactions_with_vendors.csv`. Other options:

```bash
python -m vendor_extractor.main bank.csv result.csv             # choose the output file
python -m vendor_extractor.main bank.csv --column "Memo"        # choose the description column
```

Common column names such as `Description`, `Merchant` and `Details` are found
automatically. Rows without a clear vendor are marked `UNKNOWN` and listed in
the terminal for you to review.

Use it from Python:

```python
from vendor_extractor.extractor import VendorExtractor

VendorExtractor().extract("SQ *BLUE BOTTLE COFFEE SAN FRANCISCO CA")  # "BLUE BOTTLE COFFEE"
```

## How it works

Each description goes through these steps until one gives an answer:

1. **Exact match:** look up the whole description in a list of known answers.
2. **Remove the processor code**, such as `SQ *` (Square) or `TST*` (Toast).
3. **Known vendor:** check whether it starts with a familiar name, such as `UBER EATS`.
4. **Remove noise:** links, phone numbers, cities, states and countries.
5. **Web address:** `stripe.io` becomes `STRIPE`.
6. **First phrase:** keep the words before a `*`, a number or a two-letter code.

## Improve the results

- **Add a vendor:** edit `src/vendor_extractor/rules.py`. Put specific patterns above general ones.
- **Add a city, state or country:** edit `src/vendor_extractor/data/locations.csv`.

Then add an example to `tests/test_extractor.py` and run the tests.

## Known limits

The rules are guesses, so check important results. Place names and codes are
removed wherever they appear, even inside a vendor's name:

| Description | Result |
|---|---|
| `CHICAGO PIZZA CHICAGO IL` | PIZZA |
| `IN-N-OUT BURGER` | -N-OUT |
| `TOYS R US` | TOYS R |

The fix for vendors like these is to add them to `rules.py`.

## Test

```bash
pytest
```

## Project layout

| Path | Contents |
|---|---|
| `src/vendor_extractor/main.py` | Command line program |
| `src/vendor_extractor/extractor.py` | Turns one description into a vendor |
| `src/vendor_extractor/rules.py` | Prefixes, exact matches and vendor patterns |
| `src/vendor_extractor/csv_processing.py` | Finds the column and adds `Vendor` |
| `src/vendor_extractor/data/locations.csv` | Cities, states and countries |
| `examples/transactions.csv` | Example data |
| `tests/` | Tests |

`.gitignore` skips other CSV files, so real transactions aren't committed by accident.

## Ideas for later

- Use an AI model for descriptions the rules can't solve
- Email the finished file

## Branches

- `main`: stable code
- `development`: finished work is merged and tested here first

Create a branch from `development` for each change and open a pull request into
`development`. When it is tested, open one from `development` to `main`.
