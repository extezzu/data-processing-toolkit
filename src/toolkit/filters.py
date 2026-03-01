"""Row filtering operations for the toolkit."""

import operator

import pandas as pd

from toolkit.utils import validate_columns

OPERATORS: dict[str, object] = {
    "eq": operator.eq,
    "ne": operator.ne,
    "gt": operator.gt,
    "ge": operator.ge,
    "lt": operator.lt,
    "le": operator.le,
}


def filter_equals(df: pd.DataFrame, column: str, value: str) -> pd.DataFrame:
    """Filter rows where column equals value.

    Attempts numeric comparison if the value is numeric.

    Args:
        df: Input DataFrame.
        column: Column to filter on.
        value: Value to match.

    Returns:
        Filtered DataFrame.
    """
    validate_columns(df, [column])
    numeric_val = _try_numeric(value)

    if numeric_val is not None and pd.api.types.is_numeric_dtype(df[column]):
        return df[df[column] == numeric_val].reset_index(drop=True)
    return df[df[column].astype(str) == value].reset_index(drop=True)


def filter_not_equals(df: pd.DataFrame, column: str, value: str) -> pd.DataFrame:
    """Filter rows where column does not equal value.

    Args:
        df: Input DataFrame.
        column: Column to filter on.
        value: Value to exclude.

    Returns:
        Filtered DataFrame.
    """
    validate_columns(df, [column])
    numeric_val = _try_numeric(value)

    if numeric_val is not None and pd.api.types.is_numeric_dtype(df[column]):
        return df[df[column] != numeric_val].reset_index(drop=True)
    return df[df[column].astype(str) != value].reset_index(drop=True)


def filter_contains(df: pd.DataFrame, column: str, pattern: str) -> pd.DataFrame:
    """Filter rows where column contains pattern (case-insensitive).

    Args:
        df: Input DataFrame.
        column: Column to search.
        pattern: Substring pattern to match.

    Returns:
        Filtered DataFrame.
    """
    validate_columns(df, [column])
    mask = df[column].astype(str).str.contains(pattern, case=False, na=False)
    return df[mask].reset_index(drop=True)


def filter_comparison(df: pd.DataFrame, column: str, op: str, value: str) -> pd.DataFrame:
    """Filter rows by numeric comparison.

    Args:
        df: Input DataFrame.
        column: Column to compare.
        op: Operator name from OPERATORS ('gt', 'ge', 'lt', 'le').
        value: Numeric value to compare against.

    Returns:
        Filtered DataFrame.

    Raises:
        ValueError: If value is not numeric or operator is invalid.
    """
    validate_columns(df, [column])

    if op not in OPERATORS:
        raise ValueError(f"Invalid operator '{op}'. Choose from: {', '.join(OPERATORS)}")

    numeric_val = _try_numeric(value)
    if numeric_val is None:
        raise ValueError(f"Value '{value}' is not numeric. Comparison requires a number.")

    col_data = pd.to_numeric(df[column], errors="coerce")
    op_func = OPERATORS[op]
    mask = op_func(col_data, numeric_val)
    return df[mask.fillna(False)].reset_index(drop=True)


def apply_filter(df: pd.DataFrame, column: str, condition: str, value: str) -> pd.DataFrame:
    """Apply a filter condition to a DataFrame.

    This is the main entry point that dispatches to specific filter functions.

    Args:
        df: Input DataFrame.
        column: Column to filter on.
        condition: One of 'eq', 'ne', 'gt', 'ge', 'lt', 'le', 'contains'.
        value: Value to filter by.

    Returns:
        Filtered DataFrame.

    Raises:
        ValueError: If condition is not recognized.
    """
    dispatch = {
        "eq": filter_equals,
        "ne": filter_not_equals,
        "contains": filter_contains,
    }

    if condition in dispatch:
        return dispatch[condition](df, column, value)

    if condition in ("gt", "ge", "lt", "le"):
        return filter_comparison(df, column, condition, value)

    valid = [*dispatch, "gt", "ge", "lt", "le"]
    raise ValueError(f"Unknown condition '{condition}'. Choose from: {', '.join(valid)}")


def _try_numeric(value: str) -> float | None:
    """Try to convert a string to a number.

    Args:
        value: String value to convert.

    Returns:
        Float if conversion succeeds, None otherwise.
    """
    try:
        return float(value)
    except (ValueError, TypeError):
        return None
