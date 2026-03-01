"""Integration tests for the CLI commands."""

import json

import pandas as pd
import pytest
from click.testing import CliRunner

from toolkit.cli import cli


@pytest.fixture
def runner():
    """Create a Click test runner."""
    return CliRunner()


@pytest.fixture
def csv_file(tmp_path):
    """Create a CSV file with test data."""
    df = pd.DataFrame(
        {
            "id": [1, 2, 3, 2, 4],
            "name": ["  Alice  ", "Bob", "Carol", "Bob", "David"],
            "age": [30, 25, None, 25, 28],
            "score": [85.5, 92.0, 78.3, 92.0, 95.1],
        }
    )
    path = tmp_path / "test.csv"
    df.to_csv(path, index=False)
    return path


@pytest.fixture
def products_file(tmp_path):
    """Create a products CSV for merge tests."""
    df = pd.DataFrame(
        {
            "id": [1, 2, 3, 4, 5],
            "product": ["A", "B", "C", "D", "E"],
        }
    )
    path = tmp_path / "products.csv"
    df.to_csv(path, index=False)
    return path


class TestCleanCommand:
    def test_basic_clean(self, runner, csv_file, tmp_path):
        output = tmp_path / "cleaned.csv"
        result = runner.invoke(cli, ["clean", str(csv_file), "-o", str(output)])
        assert result.exit_code == 0
        assert output.exists()

    def test_clean_with_missing_drop(self, runner, csv_file, tmp_path):
        output = tmp_path / "cleaned.csv"
        result = runner.invoke(
            cli,
            [
                "clean",
                str(csv_file),
                "-o",
                str(output),
                "--missing",
                "drop",
            ],
        )
        assert result.exit_code == 0
        df = pd.read_csv(output)
        assert df["age"].notna().all()

    def test_clean_no_deduplicate(self, runner, csv_file, tmp_path):
        output = tmp_path / "cleaned.csv"
        result = runner.invoke(
            cli,
            [
                "clean",
                str(csv_file),
                "-o",
                str(output),
                "--no-deduplicate",
            ],
        )
        assert result.exit_code == 0
        df = pd.read_csv(output)
        assert len(df) == 5

    def test_clean_quiet_mode(self, runner, csv_file, tmp_path):
        output = tmp_path / "cleaned.csv"
        result = runner.invoke(cli, ["-q", "clean", str(csv_file), "-o", str(output)])
        assert result.exit_code == 0


class TestMergeCommand:
    def test_merge_two_files(self, runner, csv_file, products_file, tmp_path):
        output = tmp_path / "merged.csv"
        result = runner.invoke(
            cli,
            [
                "merge",
                str(csv_file),
                str(products_file),
                "--on",
                "id",
                "--how",
                "inner",
                "-o",
                str(output),
            ],
        )
        assert result.exit_code == 0
        assert output.exists()

    def test_merge_left_join(self, runner, csv_file, products_file, tmp_path):
        output = tmp_path / "merged.csv"
        result = runner.invoke(
            cli,
            [
                "merge",
                str(csv_file),
                str(products_file),
                "--on",
                "id",
                "--how",
                "left",
                "-o",
                str(output),
            ],
        )
        assert result.exit_code == 0


class TestConvertCommand:
    def test_csv_to_json(self, runner, csv_file, tmp_path):
        output = tmp_path / "output.json"
        result = runner.invoke(cli, ["convert", str(csv_file), "-o", str(output)])
        assert result.exit_code == 0
        assert output.exists()

        with open(output) as f:
            data = json.load(f)
        assert len(data) == 5

    def test_csv_to_xlsx(self, runner, csv_file, tmp_path):
        output = tmp_path / "output.xlsx"
        result = runner.invoke(cli, ["convert", str(csv_file), "-o", str(output)])
        assert result.exit_code == 0
        assert output.exists()


class TestStatsCommand:
    def test_stats_output(self, runner, csv_file):
        result = runner.invoke(cli, ["stats", str(csv_file)])
        assert result.exit_code == 0

    def test_stats_export_json(self, runner, csv_file, tmp_path):
        output = tmp_path / "stats.json"
        result = runner.invoke(cli, ["stats", str(csv_file), "-o", str(output)])
        assert result.exit_code == 0
        assert output.exists()


class TestFilterCommand:
    def test_filter_equals(self, runner, csv_file, tmp_path):
        output = tmp_path / "filtered.csv"
        result = runner.invoke(
            cli,
            [
                "filter",
                str(csv_file),
                "--column",
                "name",
                "--condition",
                "eq",
                "--value",
                "Bob",
                "-o",
                str(output),
            ],
        )
        assert result.exit_code == 0
        df = pd.read_csv(output)
        assert all(df["name"].str.strip() == "Bob")

    def test_filter_gt(self, runner, csv_file, tmp_path):
        output = tmp_path / "filtered.csv"
        result = runner.invoke(
            cli,
            [
                "filter",
                str(csv_file),
                "--column",
                "score",
                "--condition",
                "gt",
                "--value",
                "90",
                "-o",
                str(output),
            ],
        )
        assert result.exit_code == 0
        df = pd.read_csv(output)
        assert all(df["score"] > 90)

    def test_filter_contains(self, runner, csv_file, tmp_path):
        output = tmp_path / "filtered.csv"
        result = runner.invoke(
            cli,
            [
                "filter",
                str(csv_file),
                "--column",
                "name",
                "--condition",
                "contains",
                "--value",
                "ob",
                "-o",
                str(output),
            ],
        )
        assert result.exit_code == 0


class TestSplitCommand:
    def test_split_by_rows(self, runner, csv_file, tmp_path):
        output_dir = tmp_path / "chunks"
        result = runner.invoke(
            cli,
            [
                "split",
                str(csv_file),
                "--rows",
                "2",
                "-o",
                str(output_dir),
            ],
        )
        assert result.exit_code == 0
        assert output_dir.exists()

    def test_split_by_column(self, runner, csv_file, tmp_path):
        output_dir = tmp_path / "by_name"
        result = runner.invoke(
            cli,
            [
                "split",
                str(csv_file),
                "--by-column",
                "name",
                "-o",
                str(output_dir),
            ],
        )
        assert result.exit_code == 0

    def test_split_no_option(self, runner, csv_file, tmp_path):
        output_dir = tmp_path / "out"
        result = runner.invoke(cli, ["split", str(csv_file), "-o", str(output_dir)])
        assert result.exit_code != 0


class TestVersionFlag:
    def test_version(self, runner):
        result = runner.invoke(cli, ["--version"])
        assert "1.0.0" in result.output
