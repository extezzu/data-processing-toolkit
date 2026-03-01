"""File merging operations for the toolkit."""

from pathlib import Path

import click
import pandas as pd
from tqdm import tqdm

from toolkit.utils import read_file, validate_columns


def merge_files(paths: list[Path], *, on: str, how: str = "inner") -> pd.DataFrame:
    """Merge multiple data files by a common column.

    Args:
        paths: List of file paths to merge.
        on: Column name to merge on.
        how: Join type — 'inner', 'outer', 'left', 'right'.

    Returns:
        Merged DataFrame.

    Raises:
        ValueError: If fewer than 2 files provided.
        click.BadParameter: If merge column is missing from any file.
    """
    min_files = 2
    if len(paths) < min_files:
        raise ValueError("At least 2 files are required for merging.")

    valid_joins = {"inner", "outer", "left", "right"}
    if how not in valid_joins:
        raise click.BadParameter(
            f"Invalid join type '{how}'. Choose from: {', '.join(sorted(valid_joins))}"
        )

    result = read_file(paths[0])
    validate_columns(result, [on])

    for i, path in enumerate(tqdm(paths[1:], desc="Merging files"), start=1):
        next_df = read_file(path)
        validate_columns(next_df, [on])
        result = pd.merge(result, next_df, on=on, how=how, suffixes=("", f"_{i}"))

    return result


def concatenate_files(paths: list[Path]) -> pd.DataFrame:
    """Concatenate multiple files vertically by stacking rows.

    Args:
        paths: List of file paths to concatenate.

    Returns:
        Concatenated DataFrame.

    Raises:
        ValueError: If no files provided.
    """
    if not paths:
        raise ValueError("At least 1 file is required for concatenation.")

    frames = [read_file(path) for path in tqdm(paths, desc="Reading files")]

    return pd.concat(frames, ignore_index=True)
