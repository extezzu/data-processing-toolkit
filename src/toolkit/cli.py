"""Click CLI entry point for the data processing toolkit."""

from pathlib import Path

import click
import pandas as pd

from toolkit import __version__
from toolkit.cleaner import clean_dataframe
from toolkit.converter import convert_file
from toolkit.filters import apply_filter
from toolkit.merger import concatenate_files, merge_files
from toolkit.splitter import split_by_column, split_by_rows
from toolkit.stats import export_stats_report, generate_summary, print_stats_report
from toolkit.utils import (
    format_row_count,
    print_error,
    print_info,
    print_success,
    read_file,
    write_file,
)


@click.group()
@click.version_option(version=__version__, prog_name="dpt")
@click.option("-v", "--verbose", is_flag=True, help="Enable verbose output.")
@click.option("-q", "--quiet", is_flag=True, help="Suppress non-essential output.")
@click.pass_context
def cli(ctx: click.Context, verbose: bool, quiet: bool) -> None:
    """Data Processing Toolkit — process CSV, Excel, and JSON files."""
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose
    ctx.obj["quiet"] = quiet


@cli.command()
@click.argument("input_file", type=click.Path(exists=True, path_type=Path))
@click.option("-o", "--output", type=click.Path(path_type=Path), help="Output file path.")
@click.option("--deduplicate/--no-deduplicate", default=True, help="Remove duplicates.")
@click.option("--strip/--no-strip", default=True, help="Strip whitespace from strings.")
@click.option(
    "--missing",
    type=click.Choice(["drop", "fill", "mean", "median", "mode", "none"]),
    default="none",
    help="Strategy for handling missing values.",
)
@click.option("--fill-value", default=None, help="Fill value when --missing=fill.")
@click.option("--normalize", is_flag=True, help="Auto-detect and convert column types.")
@click.pass_context
def clean(  # noqa: PLR0913
    ctx: click.Context,
    input_file: Path,
    output: Path | None,
    deduplicate: bool,
    strip: bool,
    missing: str,
    fill_value: str | None,
    normalize: bool,
) -> None:
    """Clean data: remove duplicates, strip whitespace, handle missing values."""
    try:
        df = read_file(input_file)
        if not ctx.obj["quiet"]:
            print_info(f"Loaded {format_row_count(len(df))} rows from {input_file.name}")

        result = clean_dataframe(
            df,
            deduplicate=deduplicate,
            strip=strip,
            missing_strategy=missing,
            fill_value=fill_value,
            normalize=normalize,
        )

        _write_or_print(result["data"], output, ctx)
        _print_clean_report(result["report"], ctx)

    except (click.BadParameter, ValueError) as exc:
        print_error(str(exc))
        raise SystemExit(1) from exc


@cli.command()
@click.argument("files", nargs=-1, required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--on", required=True, help="Column name to merge on.")
@click.option(
    "--how",
    type=click.Choice(["inner", "outer", "left", "right"]),
    default="inner",
    help="Join type.",
)
@click.option(
    "-o",
    "--output",
    required=True,
    type=click.Path(path_type=Path),
    help="Output file.",
)
@click.option("--concat", is_flag=True, help="Concatenate files instead of merging.")
@click.pass_context
def merge(  # noqa: PLR0913
    ctx: click.Context,
    files: tuple[Path, ...],
    on: str,
    how: str,
    output: Path,
    concat: bool,
) -> None:
    """Merge multiple data files by a common column."""
    try:
        file_list = list(files)
        if not ctx.obj["quiet"]:
            print_info(f"Merging {len(file_list)} files")

        result = concatenate_files(file_list) if concat else merge_files(file_list, on=on, how=how)

        write_file(result, output)
        print_success(f"Merged result: {format_row_count(len(result))} rows → {output}")

    except (click.BadParameter, ValueError) as exc:
        print_error(str(exc))
        raise SystemExit(1) from exc


@cli.command()
@click.argument("input_file", type=click.Path(exists=True, path_type=Path))
@click.option(
    "-o",
    "--output",
    required=True,
    type=click.Path(path_type=Path),
    help="Output file.",
)
@click.pass_context
def convert(ctx: click.Context, input_file: Path, output: Path) -> None:
    """Convert a file between CSV, Excel, and JSON formats."""
    try:
        row_count = convert_file(input_file, output)
        if not ctx.obj["quiet"]:
            suffix_in = input_file.suffix
            suffix_out = output.suffix
            print_success(
                f"Converted {suffix_in} → {suffix_out}: "
                f"{format_row_count(row_count)} rows → {output}"
            )

    except click.BadParameter as exc:
        print_error(str(exc))
        raise SystemExit(1) from exc


@cli.command()
@click.argument("input_file", type=click.Path(exists=True, path_type=Path))
@click.option("-o", "--output", type=click.Path(path_type=Path), help="Export as JSON.")
@click.pass_context
def stats(ctx: click.Context, input_file: Path, output: Path | None) -> None:
    """Generate summary statistics for a data file."""
    try:
        df = read_file(input_file)
        if not ctx.obj["quiet"]:
            print_info(f"Analyzing {input_file.name}")

        summary = generate_summary(df)
        print_stats_report(summary)

        if output:
            export_stats_report(summary, output)
            print_success(f"Report exported to {output}")

    except click.BadParameter as exc:
        print_error(str(exc))
        raise SystemExit(1) from exc


@cli.command(name="filter")
@click.argument("input_file", type=click.Path(exists=True, path_type=Path))
@click.option("--column", required=True, help="Column to filter on.")
@click.option(
    "--condition",
    required=True,
    type=click.Choice(["eq", "ne", "gt", "ge", "lt", "le", "contains"]),
    help="Filter condition.",
)
@click.option("--value", required=True, help="Value to filter by.")
@click.option("-o", "--output", type=click.Path(path_type=Path), help="Output file path.")
@click.pass_context
def filter_cmd(  # noqa: PLR0913
    ctx: click.Context,
    input_file: Path,
    column: str,
    condition: str,
    value: str,
    output: Path | None,
) -> None:
    """Filter rows by column conditions."""
    try:
        df = read_file(input_file)
        original_count = len(df)

        result = apply_filter(df, column, condition, value)

        if not ctx.obj["quiet"]:
            print_info(
                f"Filtered: {format_row_count(original_count)} → "
                f"{format_row_count(len(result))} rows"
            )

        _write_or_print(result, output, ctx)

    except (click.BadParameter, ValueError) as exc:
        print_error(str(exc))
        raise SystemExit(1) from exc


@cli.command()
@click.argument("input_file", type=click.Path(exists=True, path_type=Path))
@click.option("--rows", type=int, help="Number of rows per chunk.")
@click.option("--by-column", help="Column to split by unique values.")
@click.option(
    "-o",
    "--output-dir",
    required=True,
    type=click.Path(path_type=Path),
    help="Output directory.",
)
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["csv", "xlsx", "json"]),
    help="Output format (defaults to input format).",
)
@click.pass_context
def split(  # noqa: PLR0913
    ctx: click.Context,
    input_file: Path,
    rows: int | None,
    by_column: str | None,
    output_dir: Path,
    output_format: str | None,
) -> None:
    """Split a large file into smaller chunks."""
    if not rows and not by_column:
        print_error("Specify either --rows or --by-column.")
        raise SystemExit(1)

    try:
        df = read_file(input_file)
        suffix = f".{output_format}" if output_format else input_file.suffix

        if rows:
            paths = split_by_rows(df, rows, output_dir, input_file.stem, suffix)
        else:
            paths = split_by_column(df, by_column, output_dir, suffix)

        if not ctx.obj["quiet"]:
            print_success(f"Created {len(paths)} files in {output_dir}")

    except (click.BadParameter, ValueError) as exc:
        print_error(str(exc))
        raise SystemExit(1) from exc


def _write_or_print(
    df: pd.DataFrame,
    output: Path | None,
    ctx: click.Context,
) -> None:
    """Write result to file or print preview.

    Args:
        df: Result DataFrame.
        output: Output path, or None for stdout preview.
        ctx: Click context.
    """
    if output:
        write_file(df, output)
        if not ctx.obj["quiet"]:
            print_success(f"Saved {format_row_count(len(df))} rows → {output}")
    elif not ctx.obj["quiet"]:
        click.echo(df.to_string(index=False))


def _print_clean_report(report: dict, ctx: click.Context) -> None:
    """Print cleaning report summary.

    Args:
        report: Cleaning stats dict.
        ctx: Click context.
    """
    if ctx.obj["quiet"]:
        return

    parts: list[str] = []
    if "duplicates_removed" in report:
        parts.append(f"duplicates removed: {report['duplicates_removed']}")
    if "missing_handled" in report:
        parts.append(f"rows with missing values: {report['missing_handled']}")
    parts.append(
        f"{format_row_count(report['original_rows'])} → "
        f"{format_row_count(report['final_rows'])} rows"
    )
    print_info(" | ".join(parts))
