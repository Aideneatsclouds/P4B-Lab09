from pathlib import Path

import pandas as pd

from tables import clean_expression, load_expression

DATA = Path(__file__).resolve().parents[1] / "data"


def test_clean_expression_does_not_modify_input():
    raw = load_expression(DATA / "expression_raw.csv")
    snapshot = raw.copy(deep=True)
    clean_expression(raw)
    pd.testing.assert_frame_equal(raw, snapshot)


def test_clean_expression_normalises_before_dedup_and_keeps_most_complete():
    df = pd.DataFrame(
        {
            "sample": ["s01 ", "S01", "S02"],
            "condition": ["Treated", " treated ", "CONTROL"],
            "gene_A": [None, 10.0, 4.0],
            "gene_B": [2.0, 5.0, 6.0],
        }
    )
    cleaned, log = clean_expression(df)

    assert log == {
        "rows_in": 3,
        "rows_out": 2,
        "duplicates_removed": 1,
        "invalid_removed": 0,
        "missing_filled": 0,
    }
    assert list(cleaned["sample"]) == ["S01", "S02"]
    assert list(cleaned["condition"]) == ["treated", "control"]
    assert cleaned.loc[0, "gene_A"] == 10.0


def test_clean_expression_is_idempotent():
    raw = load_expression(DATA / "expression_raw.csv")
    cleaned_once, _ = clean_expression(raw)
    cleaned_twice, log_twice = clean_expression(cleaned_once)

    pd.testing.assert_frame_equal(cleaned_once, cleaned_twice)
    assert log_twice["duplicates_removed"] == 0
    assert log_twice["invalid_removed"] == 0
    assert log_twice["missing_filled"] == 0