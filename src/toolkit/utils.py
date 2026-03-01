"""Shared utilities for the data processing toolkit."""

from pathlib import Path

import click
import pandas as pd
from rich.console import Console

SUPPORTED_FORMATS: set[str] = {".csv", ".xlsx", ".xls", ".json"}

console = Console(stderr=True)


def read_file(path: Path, *, sheet_name: str | None = None) -> pd.DataFrame:
    """Read a data file into a DataFrame.

    Supports CSV, Excel (.xlsx/.xls), and JSON formats.
    Detects format from file extension.

    Args:
        path: Path to the input file.
        sheet_name: Sheet name for Excel files.

    Returns:
        DataFrame with file contents.

    Raises:
        click.BadParameter: If file format is unsupported or read fails.
    """
    if not path.exists():
        raise click.BadParameter(f"File not found: {path}")

    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_FORMATS:
        raise click.BadParameter(
            f"Unsupported format '{suffix}'. Use: {', '.join(sorted(SUPPORTED_FORMATS))}"
        )

    try:
        if suffix == ".csv":
            return pd.read_csv(path)
        if suffix in (".xlsx", ".xls"):
            return pd.read_excel(path, sheet_name=sheet_name or 0)
        return pd.read_json(path)
    except Exception as exc:
        raise click.BadParameter(f"Failed to read {path.name}: {exc}") from exc


def write_file(df: pd.DataFrame, path: Path, *, index: bool = False) -> None:
    """Write a DataFrame to a file.

    Args:
        df: DataFrame to write.
        path: Output file path.
        index: Whether to include index column.

    Raises:
        click.BadParameter: If output format is unsupported.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    suffix = path.suffix.lower()

    if suffix not in SUPPORTED_FORMATS:
        raise click.BadParameter(
            f"Unsupported output format '{suffix}'. Use: {', '.join(sorted(SUPPORTED_FORMATS))}"
        )

    if suffix == ".csv":
        df.to_csv(path, index=index)
    elif suffix in (".xlsx", ".xls"):
        df.to_excel(path, index=index, engine="openpyxl")
    elif suffix == ".json":
        df.to_json(path, orient="records", indent=2, force_ascii=False)


def validate_columns(df: pd.DataFrame, columns: list[str]) -> None:
    """Validate that all specified columns exist in the DataFrame.

    Args:
        df: DataFrame to check.
        columns: Column names that must exist.

    Raises:
        click.BadParameter: If any column is missing.
    """
    missing = [col for col in columns if col not in df.columns]
    if missing:
        available = ", ".join(df.columns.tolist())
        raise click.BadParameter(
            f"Column(s) not found: {', '.join(missing)}. Available: {available}"
        )


def print_success(message: str) -> None:
    """Print a success message in green."""
    console.print(f"[green]✓[/green] {message}")


def print_error(message: str) -> None:
    """Print an error message in red."""
    console.print(f"[red]✗[/red] {message}")


def print_info(message: str) -> None:
    """Print an info message in blue."""
    console.print(f"[blue]i[/blue] {message}")


def format_row_count(count: int) -> str:
    """Format a row count with thousands separator.

    Args:
        count: Number to format.

    Returns:
        Formatted string with comma separators.
    """
    return f"{count:,}"
