"""File splitting operations for the toolkit."""

import re
from pathlib import Path

import pandas as pd
from tqdm import tqdm

from toolkit.utils import validate_columns, write_file


def split_by_rows(
    df: pd.DataFrame,
    chunk_size: int,
    output_dir: Path,
    stem: str,
    suffix: str,
) -> list[Path]:
    """Split a DataFrame into chunks by row count.

    Args:
        df: Input DataFrame.
        chunk_size: Number of rows per chunk.
        output_dir: Directory to write chunks.
        stem: Base filename without extension.
        suffix: File extension (e.g., '.csv').

    Returns:
        List of output file paths created.

    Raises:
        ValueError: If chunk_size is less than 1.
    """
    if chunk_size < 1:
        raise ValueError("Chunk size must be at least 1.")

    output_dir.mkdir(parents=True, exist_ok=True)
    total_chunks = (len(df) + chunk_size - 1) // chunk_size
    paths: list[Path] = []

    for i in tqdm(range(total_chunks), desc="Splitting"):
        start = i * chunk_size
        end = start + chunk_size
        chunk = df.iloc[start:end]
        path = output_dir / f"{stem}_part{i + 1}{suffix}"
        write_file(chunk, path)
        paths.append(path)

    return paths


def split_by_column(
    df: pd.DataFrame,
    column: str,
    output_dir: Path,
    suffix: str,
) -> list[Path]:
    """Split a DataFrame into separate files by unique column values.

    Args:
        df: Input DataFrame.
        column: Column to split on.
        output_dir: Directory to write files.
        suffix: File extension.

    Returns:
        List of output file paths created.
    """
    validate_columns(df, [column])
    output_dir.mkdir(parents=True, exist_ok=True)

    unique_values = df[column].dropna().unique()
    paths: list[Path] = []

    for val in tqdm(unique_values, desc="Splitting by value"):
        subset = df[df[column] == val]
        safe_name = _sanitize_filename(str(val))
        path = output_dir / f"{column}_{safe_name}{suffix}"
        write_file(subset, path)
        paths.append(path)

    return paths


def _sanitize_filename(name: str) -> str:
    """Sanitize a string for use as a filename.

    Args:
        name: Raw string to sanitize.

    Returns:
        Cleaned string safe for filenames.
    """
    cleaned = re.sub(r"[^\w\-.]", "_", name)
    return cleaned.strip("_") or "unnamed"
