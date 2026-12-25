# AI USE LOG

<!-- SECB3203 prompt log. Policy: PROPOSED - for approval by the SECB3203 course team before circulation to students. Fill in, then run: python tools/check_ai_log.py AI_USE_LOG.md --assessment <key> -->

- Course: SECB3203
- Assessment: Lab 9
- Student name: Yaaswiny Abbiramavally Thinaharan
- Matric no: A24CS0213
- Group ID:  n/a
- AI level: 1
- Tools cited: <UTM format, e.g. OpenAI (2026). ChatGPT (GPT-5). Retrieved 12 October 2026 from https://chat.openai.com>

## Declaration (tick exactly one)

- [ ] NIL RETURN: I did not use any generative AI tool for this assessment.
- [X] I used AI. Every interaction that influenced my work is logged below. The log is true and complete.

## Entry 1

- Date: 2026-12-26 00:05 MYT
- Tool: Gemini (Google, accessed 26 December 2026, https://gemini.google.com)
- Purpose: explain
- Prompt: Explain how to set up the virtual environment and guide me through the WinError 4551 error when installing numpy and pandas on Python 3.15.
- Output: Explained that `numpy==2.4.4` lacked a prebuilt Windows wheel for Python 3.15, causing `pip` to compile from source where Windows Application Control blocked the executable. Suggested installing prebuilt wheels or switching to Python 3.12/3.13.
- Verified by: Recreated the `venv` with Python 3.12.10, installed dependencies, and ran `python -m pytest`.
- My change: Switched to Python 3.12.10 to match `requirements.txt` and confirmed `pytest` collected the test suite cleanly.
- Used in: Local development environment setup (not used in source files)

## Entry 2

- Date: 2026-12-26 00:10 MYT
- Tool: Gemini (Google, accessed 26 December 2026, https://gemini.google.com)
- Purpose: guide
- Prompt: Guide me through T1 (`load_expression` and `validate_table`), explaining the exact validation order, message formats, and how to handle missing or text-marked gene values without modifying the input DataFrame.
- Output: Guided through returning `pd.read_csv(path)` for `load_expression` and checking missing columns, duplicate normalised sample IDs, negative/missing gene values via `pd.to_numeric(..., errors="coerce")`, and condition normalisation/unknown labels in exact order.
- Verified by: Ran `python -m pytest` (`test_validate_visible` passed) and `ruff check src`.
- My change: Implemented the validation checks in `src/tables.py` using the `raw_cond.notna()` guard so actual `NaN` values are not converted to the string `"nan"`.
- Used in: `src/tables.py` (`load_expression`, `validate_table`)

## Entry 3

- Date: 2026-12-26 00:14 MYT
- Tool: Gemini (Google, accessed 26 December 2026, https://gemini.google.com)
- Purpose: guide
- Prompt: Guide me through T2 (`clean_expression`), explaining the required order of cleaning steps, how to keep the most complete duplicate row on a tie, and how to compute the median fill and cleaning log without mutating the input.
- Output: Guided through copying the DataFrame, normalising `sample` and `condition`, coercing gene columns to numeric, sorting by missing count with `kind="mergesort"` before dropping duplicates, filtering out negative/invalid rows, then filling remaining NaNs with column medians.
- Verified by: Ran `python -m pytest` (`test_clean_log_visible` and `test_input_not_modified_visible` passed) and verified the log matched `{'rows_in': 25, 'rows_out': 23, 'duplicates_removed': 1, 'invalid_removed': 1, 'missing_filled': 2}`.
- My change: Adopted the `mergesort` tie-breaking strategy and restored the original column order with a reset index before returning `(cleaned, log)`.
- Used in: `src/tables.py` (`clean_expression`)

## Entry 4

- Date: 2026-12-26 00:18 MYT
- Tool: Gemini (Google, accessed 26 December 2026, https://gemini.google.com)
- Purpose: explain
- Prompt: Explain the requirements and safety checks for T3 (`merge_metadata`), including how to detect unmatched expression samples and why `validate='one_to_one'` is needed.
- Output: Explained checking `set(expr['sample']) - set(meta['sample'])` to raise a `ValueError` for missing metadata IDs, then using `pd.merge(expr, meta, on='sample', how='left', validate='one_to_one')` to preserve expression order and catch duplicate keys loudly.
- Verified by: Ran `python -m pytest` (`test_merge_visible` passed).
- My change: Implemented the left merge with explicit unmatched-sample validation and `validate='one_to_one'` in `src/tables.py`.
- Used in: `src/tables.py` (`merge_metadata`)

## Entry 5

- Date: 2026-12-26 00:20 MYT
- Tool: Gemini (Google, accessed 26 December 2026, https://gemini.google.com)
- Purpose: debug
- Prompt: Explain why `group_summary` raises `ValueError: Length mismatch: Expected axis has 4 elements, new values have 3 elements` when flattening MultiIndex columns, and guide me on fixing it.
- Output: Explained that `as_index=False` kept `'condition'` as the first column, giving 4 columns total, while skipping it in the loop produced only 3 flattened names. Recommended including the `by` column name when flattening (or keeping `as_index=True` until after flattening).
- Verified by: Ran `python -m pytest` (`test_summary_and_long_visible` passed) and `ruff check src`.
- My change: Removed the `continue` statement that skipped `by_cols` in the flattening loop and returned `grouped.loc[:, ordered_cols]`.
- Used in: `src/tables.py` (`group_summary`)

## Entry 6

- Date: 2026-12-26 00:23 MYT
- Tool: Gemini (Google, accessed 26 December 2026, https://gemini.google.com)
- Purpose: tests-plan
- Prompt: Guide me on what tests to write for T5 in `tests/test_lab09_tables.py` to test `clean_expression`, including proving the input DataFrame is not modified.
- Output: Suggested three test functions: checking input immutability with `copy(deep=True)` and `pd.testing.assert_frame_equal`, verifying normalisation before deduplication keeps the most complete row, and checking idempotency on an already-cleaned table.
- Verified by: Ran `python -m pytest` across all visible and custom tests and checked `ruff check src`.
- My change: Wrote and saved the three test functions in `tests/test_lab09_tables.py` using `expression_raw.csv` and a small synthetic DataFrame.
- Used in: `tests/test_lab09_tables.py` (`test_clean_expression_does_not_modify_input`, `test_clean_expression_normalises_before_dedup_and_keeps_most_complete`, `test_clean_expression_is_idempotent`)

<!-- Copy the whole 'Entry' block for each extra interaction: ## Entry 2, ## Entry 3 ... -->
