"""Format conversion operations for the toolkit."""

from pathlib import Path

from toolkit.utils import read_file, write_file


def convert_file(input_path: Path, output_path: Path) -> int:
    """Convert a data file between CSV, Excel, and JSON formats.

    Format is auto-detected from file extensions.

    Args:
        input_path: Source file path.
        output_path: Destination file path.

    Returns:
        Number of rows in the converted file.
    """
    df = read_file(input_path)
    write_file(df, output_path)
    return len(df)
