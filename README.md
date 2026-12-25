# SECB3203 Lab 9 - Pandas

Student: Yaaswiny Abbiramavally Thinaharan, A24CS0213

## Setup
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt

## Run
    python -m pytest                 # all tests
    ruff check src                   # style check

## What is in this repository
- `src/tables.py` : load_expression, validate_table, clean_expression, merge_metadata, group_summary, to_long (my code)
- `data/` : synthetic expression_raw.csv, sample_metadata.csv and expression_ml.csv (read-only, never edit raw data)
- `tests/` : visible tests and my own tests (`test_lab09_tables.py`)
- `AI_USE_LOG.md` : my AI prompt log (or nil return)

## Notes
All data are synthetic.

Cleaning log (`expression_raw.csv`):
`{'rows_in': 25, 'rows_out': 23, 'duplicates_removed': 1, 'invalid_removed': 1, 'missing_filled': 2}`

Question for the collaborator:
Could you double-check the raw lab record for the duplicate sample (`S01`) and the row with the negative expression value—specifically whether the negative value was a data-entry typo (e.g., an accidental minus sign) that should be corrected rather than dropped, and confirm that the 2 missing values were truly missing at random before we impute them with the column median?