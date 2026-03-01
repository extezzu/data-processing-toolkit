"""Statistical analysis operations for the toolkit."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from rich.console import Console
from rich.table import Table

console = Console()


def generate_summary(df: pd.DataFrame) -> dict:
    """Generate summary statistics for a DataFrame.

    Args:
        df: Input DataFrame.

    Returns:
        Dict with shape, column details, missing/duplicate counts, memory usage.
    """
    columns_info = [_column_info(df, col) for col in df.columns]

    return {
        "shape": {"rows": len(df), "columns": len(df.columns)},
        "columns": columns_info,
        "missing_total": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "memory_usage": int(df.memory_usage(deep=True).sum()),
    }


def _column_info(df: pd.DataFrame, col: str) -> dict:
    """Build info dict for a single column.

    Args:
        df: Source DataFrame.
        col: Column name.

    Returns:
        Dict with column metadata and statistics.
    """
    series = df[col]
    null_count = int(series.isna().sum())
    info: dict = {
        "name": col,
        "dtype": str(series.dtype),
        "non_null": int(series.notna().sum()),
        "null_count": null_count,
        "null_pct": round(null_count / len(df) * 100, 1) if len(df) > 0 else 0.0,
        "unique": int(series.nunique()),
    }

    if pd.api.types.is_numeric_dtype(series):
        info.update(_numeric_stats(series))

    return info


def _numeric_stats(series: pd.Series) -> dict:
    """Compute numeric statistics for a series.

    Args:
        series: Numeric pandas Series.

    Returns:
        Dict with mean, std, min, max, median.
    """
    return {
        "mean": _safe_float(series.mean()),
        "std": _safe_float(series.std()),
        "min": _safe_float(series.min()),
        "max": _safe_float(series.max()),
        "median": _safe_float(series.median()),
    }


def _safe_float(value: object) -> float | None:
    """Convert a value to float, returning None for NaN/inf.

    Args:
        value: Value to convert.

    Returns:
        Float value or None if not finite.
    """
    try:
        result = float(value)
        return result if np.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def print_stats_report(stats: dict) -> None:
    """Print a formatted statistics report to terminal.

    Args:
        stats: Statistics dict from generate_summary.
    """
    _print_overview_table(stats)
    _print_columns_table(stats["columns"])
    _print_numeric_table(stats["columns"])


def _print_overview_table(stats: dict) -> None:
    """Print the overview summary table.

    Args:
        stats: Full statistics dict.
    """
    table = Table(title="Dataset Overview", show_header=False)
    table.add_column("Metric", style="bold")
    table.add_column("Value", justify="right")

    shape = stats["shape"]
    table.add_row("Rows", f"{shape['rows']:,}")
    table.add_row("Columns", str(shape["columns"]))
    table.add_row("Missing Values", f"{stats['missing_total']:,}")
    table.add_row("Duplicate Rows", f"{stats['duplicate_rows']:,}")
    table.add_row("Memory Usage", _format_bytes(stats["memory_usage"]))
    console.print(table)
    console.print()


def _print_columns_table(columns: list[dict]) -> None:
    """Print the column details table.

    Args:
        columns: List of column info dicts.
    """
    table = Table(title="Column Details")
    table.add_column("Column", style="cyan")
    table.add_column("Type", style="green")
    table.add_column("Non-Null", justify="right")
    table.add_column("Null", justify="right")
    table.add_column("Null %", justify="right")
    table.add_column("Unique", justify="right")

    for col in columns:
        table.add_row(
            col["name"],
            col["dtype"],
            str(col["non_null"]),
            str(col["null_count"]),
            f"{col['null_pct']}%",
            str(col["unique"]),
        )

    console.print(table)
    console.print()


def _print_numeric_table(columns: list[dict]) -> None:
    """Print statistics for numeric columns.

    Args:
        columns: List of column info dicts.
    """
    numeric = [c for c in columns if "mean" in c]
    if not numeric:
        return

    table = Table(title="Numeric Column Statistics")
    table.add_column("Column", style="cyan")
    table.add_column("Mean", justify="right")
    table.add_column("Std", justify="right")
    table.add_column("Min", justify="right")
    table.add_column("Max", justify="right")
    table.add_column("Median", justify="right")

    for col in numeric:
        table.add_row(
            col["name"],
            _fmt(col["mean"]),
            _fmt(col["std"]),
            _fmt(col["min"]),
            _fmt(col["max"]),
            _fmt(col["median"]),
        )

    console.print(table)


def _fmt(value: float | None) -> str:
    """Format a float for display.

    Args:
        value: Float to format.

    Returns:
        Formatted string or 'N/A'.
    """
    if value is None:
        return "N/A"
    return f"{value:,.2f}"


def _format_bytes(num_bytes: int) -> str:
    """Format byte count as human-readable string.

    Args:
        num_bytes: Number of bytes.

    Returns:
        Formatted string like '1.5 MB'.
    """
    bytes_per_unit = 1024
    for unit in ("B", "KB", "MB", "GB"):
        if abs(num_bytes) < bytes_per_unit:
            return f"{num_bytes:,.1f} {unit}"
        num_bytes = int(num_bytes / bytes_per_unit)
    return f"{num_bytes:,.1f} TB"


def export_stats_report(stats: dict, output_path: Path) -> None:
    """Export statistics report as JSON.

    Args:
        stats: Statistics dict from generate_summary.
        output_path: Path to write JSON report.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    serializable = json.loads(json.dumps(stats, default=_json_default))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(serializable, f, indent=2, ensure_ascii=False)


def _json_default(obj: object) -> list | float | int:
    """JSON serializer for numpy types.

    Args:
        obj: Object to serialize.

    Returns:
        JSON-serializable value.

    Raises:
        TypeError: If object is not serializable.
    """
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    raise TypeError(f"Object of type {type(obj)} is not JSON serializable")
