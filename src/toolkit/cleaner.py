"""Data cleaning operations for the toolkit."""

import pandas as pd


def remove_duplicates(
    df: pd.DataFrame, *, subset: list[str] | None = None
) -> tuple[pd.DataFrame, int]:
    """Remove duplicate rows from a DataFrame.

    Args:
        df: Input DataFrame.
        subset: Columns to consider for duplicates. All columns if None.

    Returns:
        Tuple of (cleaned DataFrame, number of duplicates removed).
    """
    before = len(df)
    cleaned = df.drop_duplicates(subset=subset, keep="first")
    removed = before - len(cleaned)
    return cleaned, removed


def strip_whitespace(df: pd.DataFrame) -> pd.DataFrame:
    """Strip leading/trailing whitespace from all string columns.

    Args:
        df: Input DataFrame.

    Returns:
        DataFrame with stripped string values.
    """
    result = df.copy()
    for col in result.select_dtypes(include=["object"]).columns:
        result[col] = result[col].str.strip()
    return result


def handle_missing(
    df: pd.DataFrame,
    *,
    strategy: str = "drop",
    fill_value: str | None = None,
) -> tuple[pd.DataFrame, int]:
    """Handle missing values in a DataFrame.

    Args:
        df: Input DataFrame.
        strategy: One of 'drop', 'fill', 'mean', 'median', 'mode'.
        fill_value: Value to fill with when strategy is 'fill'.

    Returns:
        Tuple of (processed DataFrame, number of affected rows).

    Raises:
        ValueError: If strategy is invalid.
    """
    valid = {"drop", "fill", "mean", "median", "mode"}
    if strategy not in valid:
        raise ValueError(f"Invalid strategy '{strategy}'. Choose from: {', '.join(sorted(valid))}")

    missing_before = int(df.isna().any(axis=1).sum())
    result = df.copy()

    if strategy == "drop":
        result = result.dropna()
    elif strategy == "fill":
        result = result.fillna(fill_value if fill_value is not None else "")
    elif strategy == "mean":
        result = _fill_numeric(result, "mean")
    elif strategy == "median":
        result = _fill_numeric(result, "median")
    elif strategy == "mode":
        result = _fill_with_mode(result)

    return result, missing_before


def _fill_numeric(df: pd.DataFrame, method: str) -> pd.DataFrame:
    """Fill numeric columns with mean or median.

    Args:
        df: Input DataFrame.
        method: Either 'mean' or 'median'.

    Returns:
        DataFrame with filled numeric columns.
    """
    numeric_cols = df.select_dtypes(include=["number"]).columns
    for col in numeric_cols:
        value = getattr(df[col], method)()
        df[col] = df[col].fillna(value)
    return df


def _fill_with_mode(df: pd.DataFrame) -> pd.DataFrame:
    """Fill all columns with their mode value.

    Args:
        df: Input DataFrame.

    Returns:
        DataFrame with mode-filled values.
    """
    for col in df.columns:
        mode_values = df[col].mode()
        if not mode_values.empty:
            df[col] = df[col].fillna(mode_values.iloc[0])
    return df


def normalize_types(df: pd.DataFrame) -> pd.DataFrame:
    """Auto-detect and convert column types.

    Attempts to convert string columns to numeric or datetime types
    where appropriate.

    Args:
        df: Input DataFrame.

    Returns:
        DataFrame with normalized column types.
    """
    result = df.copy()
    for col in result.select_dtypes(include=["object"]).columns:
        converted = _try_convert_column(result[col])
        result[col] = converted
    return result


def _try_convert_column(series: pd.Series) -> pd.Series:
    """Try converting a series to numeric, then datetime.

    Args:
        series: Input series to convert.

    Returns:
        Converted series, or original if conversion fails.
    """
    numeric = pd.to_numeric(series, errors="coerce")
    if numeric.notna().sum() > series.notna().sum() * 0.5:
        return numeric

    try:
        datetime_vals = pd.to_datetime(series, errors="coerce", format="mixed")
        if datetime_vals.notna().sum() > series.notna().sum() * 0.5:
            return datetime_vals
    except (ValueError, TypeError):
        pass

    return series


def clean_dataframe(  # noqa: PLR0913
    df: pd.DataFrame,
    *,
    deduplicate: bool = True,
    strip: bool = True,
    missing_strategy: str = "drop",
    fill_value: str | None = None,
    normalize: bool = False,
) -> dict:
    """Run the full cleaning pipeline on a DataFrame.

    Args:
        df: Input DataFrame.
        deduplicate: Whether to remove duplicate rows.
        strip: Whether to strip whitespace.
        missing_strategy: Strategy for missing values.
        fill_value: Fill value when strategy is 'fill'.
        normalize: Whether to normalize column types.

    Returns:
        Dict with 'data' (cleaned DataFrame) and 'report' (cleaning stats).
    """
    report: dict[str, int | str] = {"original_rows": len(df)}
    result = df.copy()

    if strip:
        result = strip_whitespace(result)

    if deduplicate:
        result, dup_count = remove_duplicates(result)
        report["duplicates_removed"] = dup_count

    if missing_strategy != "none":
        result, missing_count = handle_missing(
            result, strategy=missing_strategy, fill_value=fill_value
        )
        report["missing_handled"] = missing_count

    if normalize:
        result = normalize_types(result)

    report["final_rows"] = len(result)
    return {"data": result, "report": report}
