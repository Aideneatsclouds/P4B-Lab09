"""Weeks 9-10 - cleaning, validating, merging and summarising expression tables (pandas 3)."""
import pandas as pd

VALID_CONDITIONS = frozenset({"treated", "control"})


def _gene_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if str(c).startswith("gene_")]


def load_expression(path) -> pd.DataFrame:
    """Read an expression CSV. The file on disk is never modified."""
    return pd.read_csv(path)


def validate_table(df: pd.DataFrame) -> list[str]:
    """Return human-readable problems; an empty list means the table is clean."""
    problems: list[str] = []

    for col in ("sample", "condition"):
        if col not in df.columns:
            problems.append(f"missing column: {col}")
    if problems:
        return problems

    norm_samples = df["sample"].astype(str).str.strip().str.upper()
    dup_ids = sorted(norm_samples[norm_samples.duplicated(keep=False)].unique())
    if dup_ids:
        problems.append(f"duplicate sample ids: {', '.join(dup_ids)}")

    for gene in _gene_columns(df):
        numeric = pd.to_numeric(df[gene], errors="coerce")
        n_neg = int((numeric < 0).sum())
        if n_neg > 0:
            problems.append(f"{gene}: {n_neg} negative values")
        n_missing = int(numeric.isna().sum())
        if n_missing > 0:
            problems.append(f"{gene}: {n_missing} missing values")

    raw_cond = df["condition"]
    norm_cond = raw_cond.astype(str).str.strip().str.lower()
    needs_norm = raw_cond.notna() & (raw_cond != norm_cond)
    n_norm = int(needs_norm.sum())
    if n_norm > 0:
        problems.append(f"condition: {n_norm} labels need normalising")

    unknown = sorted(
        {val for val in norm_cond[raw_cond.notna()].unique() if val not in VALID_CONDITIONS}
    )
    if unknown:
        problems.append(f"condition: unknown labels {unknown}")

    return problems

def clean_expression(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Return (cleaned copy, log). The input is never modified.

    Order matters: normalise ids and labels, convert numbers, resolve
    duplicates (keep the most complete row, first on a tie), drop impossible
    rows (negative expression, unknown condition), then fill remaining gaps
    with the column median.
    """
    orig_cols = list(df.columns)
    gene_cols = _gene_columns(df)
    cleaned = df.copy()
    rows_in = len(cleaned)

    cleaned["sample"] = cleaned["sample"].astype(str).str.strip().str.upper()
    cleaned["condition"] = cleaned["condition"].astype(str).str.strip().str.lower()

    for gene in gene_cols:
        cleaned[gene] = pd.to_numeric(cleaned[gene], errors="coerce")

    missing_counts = cleaned[gene_cols].isna().sum(axis=1)
    cleaned = cleaned.assign(_missing_count=missing_counts)
    cleaned = cleaned.sort_values(by="_missing_count", kind="mergesort")
    before_dedup = len(cleaned)
    cleaned = cleaned.drop_duplicates(subset=["sample"], keep="first")
    duplicates_removed = before_dedup - len(cleaned)
    cleaned = cleaned.drop(columns=["_missing_count"])

    has_negative = (cleaned[gene_cols] < 0).any(axis=1)
    valid_condition = cleaned["condition"].isin(VALID_CONDITIONS)
    keep_mask = (~has_negative) & valid_condition
    before_invalid = len(cleaned)
    cleaned = cleaned.loc[keep_mask].copy()
    invalid_removed = before_invalid - len(cleaned)

    missing_filled = 0
    for gene in gene_cols:
        n_missing = int(cleaned[gene].isna().sum())
        if n_missing > 0:
            median_val = cleaned[gene].median()
            cleaned[gene] = cleaned[gene].fillna(median_val)
            missing_filled += n_missing

    
    cleaned = cleaned.loc[:, orig_cols].reset_index(drop=True)

    log = {
        "rows_in": rows_in,
        "rows_out": len(cleaned),
        "duplicates_removed": duplicates_removed,
        "invalid_removed": invalid_removed,
        "missing_filled": missing_filled,
    }
    return cleaned, log


def merge_metadata(expr: pd.DataFrame, meta: pd.DataFrame) -> pd.DataFrame:
    """Attach metadata columns to expression rows while preserving order."""
    missing = sorted(set(expr["sample"]) - set(meta["sample"]))
    if missing:
        missing_str = ", ".join(str(sample) for sample in missing)
        raise ValueError(f"Missing metadata for samples: {missing_str}")

    expr_copy = expr.copy()
    meta_copy = meta.copy()

    merged = expr_copy.merge(
        meta_copy,
        on="sample",
        how="left",
        validate="one_to_one",
        sort=False,
    )
    return merged


def group_summary(
    df: pd.DataFrame,
    by: list[str] | str,
    cols: list[str],
) -> pd.DataFrame:
    """Summarize numeric columns per group with mean, std, and count."""
    by_cols = [by] if isinstance(by, str) else list(by)
    target_cols = list(cols)

    grouped = (
        df.groupby(by_cols, as_index=False, dropna=False)[target_cols]
        .agg(["mean", "std", "count"])
    )

    flattened = []
    for col_tuple in grouped.columns:
        if isinstance(col_tuple, tuple):
            base, stat = col_tuple[0], col_tuple[1]
            flattened.append(f"{base}_{stat}" if stat else base)
        else:
            flattened.append(col_tuple)

    grouped.columns = flattened

    ordered_cols = list(by_cols)
    for col in target_cols:
        for stat in ("mean", "std", "count"):
            name = f"{col}_{stat}"
            if name in grouped.columns:
                ordered_cols.append(name)

    return grouped.loc[:, ordered_cols]

def to_long(
    df: pd.DataFrame,
    id_cols: list[str] | str,
    value_name: str = "expression",
) -> pd.DataFrame:
    """Reshape gene_* columns into long format with id_cols, gene, and value_name."""
    id_list = [id_cols] if isinstance(id_cols, str) else list(id_cols)
    gene_cols = [col for col in df.columns if col.startswith("gene_")]

    return df.melt(
        id_vars=id_list,
        value_vars=gene_cols,
        var_name="gene",
        value_name=value_name,
    )
