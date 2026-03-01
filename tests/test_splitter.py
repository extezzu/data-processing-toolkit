"""Tests for the file splitting module."""

import click
import pandas as pd
import pytest

from toolkit.splitter import split_by_column, split_by_rows


class TestSplitByRows:
    def test_even_split(self, sample_df, tmp_path):
        paths = split_by_rows(sample_df, 5, tmp_path, "data", ".csv")
        assert len(paths) == 1
        result = pd.read_csv(paths[0])
        assert len(result) == 5

    def test_uneven_split(self, sample_df, tmp_path):
        paths = split_by_rows(sample_df, 2, tmp_path, "data", ".csv")
        assert len(paths) == 3

        total_rows = sum(len(pd.read_csv(p)) for p in paths)
        assert total_rows == 5

    def test_chunk_size_one(self, sample_df, tmp_path):
        paths = split_by_rows(sample_df, 1, tmp_path, "data", ".csv")
        assert len(paths) == 5

    def test_invalid_chunk_size(self, sample_df, tmp_path):
        with pytest.raises(ValueError, match="at least 1"):
            split_by_rows(sample_df, 0, tmp_path, "data", ".csv")

    def test_creates_output_dir(self, sample_df, tmp_path):
        output_dir = tmp_path / "new_dir"
        paths = split_by_rows(sample_df, 3, output_dir, "data", ".csv")
        assert output_dir.exists()
        assert len(paths) == 2

    def test_json_output(self, sample_df, tmp_path):
        paths = split_by_rows(sample_df, 3, tmp_path, "data", ".json")
        assert all(p.suffix == ".json" for p in paths)
        assert len(paths) == 2


class TestSplitByColumn:
    def test_split_by_city(self, sample_df, tmp_path):
        paths = split_by_column(sample_df, "city", tmp_path, ".csv")
        assert len(paths) == 5

        for path in paths:
            df = pd.read_csv(path)
            assert len(df) >= 1

    def test_split_with_repeats(self, tmp_path):
        df = pd.DataFrame(
            {
                "region": ["North", "South", "North", "East", "South"],
                "value": [1, 2, 3, 4, 5],
            }
        )
        paths = split_by_column(df, "region", tmp_path, ".csv")
        assert len(paths) == 3

        total = sum(len(pd.read_csv(p)) for p in paths)
        assert total == 5

    def test_missing_column(self, sample_df, tmp_path):
        with pytest.raises(click.BadParameter, match="not found"):
            split_by_column(sample_df, "nonexistent", tmp_path, ".csv")

    def test_creates_output_dir(self, sample_df, tmp_path):
        output_dir = tmp_path / "split_output"
        split_by_column(sample_df, "city", output_dir, ".csv")
        assert output_dir.exists()
