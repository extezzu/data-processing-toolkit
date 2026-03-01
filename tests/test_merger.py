"""Tests for the file merging module."""

import click
import pandas as pd
import pytest

from toolkit.merger import concatenate_files, merge_files


class TestMergeFiles:
    def test_inner_join(self, tmp_sales_csv, tmp_products_csv):
        result = merge_files([tmp_sales_csv, tmp_products_csv], on="product_id", how="inner")
        assert "product_name" in result.columns
        assert "quantity" in result.columns
        assert len(result) > 0

    def test_left_join(self, tmp_sales_csv, tmp_products_csv):
        result = merge_files([tmp_sales_csv, tmp_products_csv], on="product_id", how="left")
        assert len(result) == 4

    def test_outer_join(self, tmp_sales_csv, tmp_products_csv):
        result = merge_files([tmp_sales_csv, tmp_products_csv], on="product_id", how="outer")
        assert len(result) >= 4

    def test_fewer_than_two_files(self, tmp_sales_csv):
        with pytest.raises(ValueError, match="At least 2 files"):
            merge_files([tmp_sales_csv], on="product_id")

    def test_missing_merge_column(self, tmp_sales_csv, tmp_path):
        other = tmp_path / "other.csv"
        pd.DataFrame({"x": [1, 2]}).to_csv(other, index=False)
        with pytest.raises(click.BadParameter, match="not found"):
            merge_files([tmp_sales_csv, other], on="product_id")

    def test_three_file_merge(self, tmp_path):
        df1 = pd.DataFrame({"key": ["a", "b"], "val1": [1, 2]})
        df2 = pd.DataFrame({"key": ["a", "b"], "val2": [3, 4]})
        df3 = pd.DataFrame({"key": ["a", "b"], "val3": [5, 6]})

        paths = []
        for i, df in enumerate([df1, df2, df3]):
            path = tmp_path / f"file{i}.csv"
            df.to_csv(path, index=False)
            paths.append(path)

        result = merge_files(paths, on="key", how="inner")
        assert len(result.columns) >= 4


class TestConcatenateFiles:
    def test_concatenate_two_files(self, tmp_path):
        df1 = pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})
        df2 = pd.DataFrame({"a": [3, 4], "b": ["z", "w"]})

        p1 = tmp_path / "f1.csv"
        p2 = tmp_path / "f2.csv"
        df1.to_csv(p1, index=False)
        df2.to_csv(p2, index=False)

        result = concatenate_files([p1, p2])
        assert len(result) == 4

    def test_no_files(self):
        with pytest.raises(ValueError, match="At least 1 file"):
            concatenate_files([])

    def test_single_file(self, tmp_csv):
        result = concatenate_files([tmp_csv])
        assert len(result) == 5
