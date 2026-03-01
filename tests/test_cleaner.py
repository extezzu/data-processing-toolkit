"""Tests for the data cleaning module."""

import pandas as pd
import pytest

from toolkit.cleaner import (
    clean_dataframe,
    handle_missing,
    normalize_types,
    remove_duplicates,
    strip_whitespace,
)


class TestRemoveDuplicates:
    def test_removes_exact_duplicates(self, dirty_df):
        result, count = remove_duplicates(dirty_df)
        assert count == 1
        assert len(result) == 5

    def test_removes_by_subset(self, dirty_df):
        _, count = remove_duplicates(dirty_df, subset=["name"])
        assert count >= 1

    def test_no_duplicates(self, sample_df):
        result, count = remove_duplicates(sample_df)
        assert count == 0
        assert len(result) == len(sample_df)

    def test_empty_dataframe(self):
        df = pd.DataFrame({"a": []})
        result, count = remove_duplicates(df)
        assert count == 0
        assert len(result) == 0

    def test_all_duplicates(self):
        df = pd.DataFrame({"a": [1, 1, 1], "b": ["x", "x", "x"]})
        result, count = remove_duplicates(df)
        assert count == 2
        assert len(result) == 1


class TestStripWhitespace:
    def test_strips_leading_trailing(self, dirty_df):
        result = strip_whitespace(dirty_df)
        names = result["name"].dropna().tolist()
        for name in names:
            assert name == name.strip()

    def test_preserves_numeric_columns(self, sample_df):
        result = strip_whitespace(sample_df)
        pd.testing.assert_series_equal(result["age"], sample_df["age"])

    def test_empty_dataframe(self):
        df = pd.DataFrame({"a": pd.Series([], dtype="object")})
        result = strip_whitespace(df)
        assert len(result) == 0


class TestHandleMissing:
    def test_drop_strategy(self, dirty_df):
        result, count = handle_missing(dirty_df, strategy="drop")
        assert result.isna().sum().sum() == 0
        assert count > 0

    def test_fill_strategy(self, dirty_df):
        result, _ = handle_missing(dirty_df, strategy="fill", fill_value="UNKNOWN")
        assert result.isna().sum().sum() == 0

    def test_mean_strategy(self):
        df = pd.DataFrame({"val": [10.0, 20.0, None, 40.0]})
        result, _ = handle_missing(df, strategy="mean")
        assert not result["val"].isna().any()

    def test_median_strategy(self):
        df = pd.DataFrame({"val": [10.0, 20.0, None, 40.0]})
        result, _ = handle_missing(df, strategy="median")
        assert not result["val"].isna().any()

    def test_mode_strategy(self):
        df = pd.DataFrame({"val": ["a", "b", "a", None]})
        result, _ = handle_missing(df, strategy="mode")
        assert not result["val"].isna().any()

    def test_invalid_strategy(self, sample_df):
        with pytest.raises(ValueError, match="Invalid strategy"):
            handle_missing(sample_df, strategy="invalid")

    def test_no_missing_values(self, sample_df):
        result, count = handle_missing(sample_df, strategy="drop")
        assert count == 0
        assert len(result) == len(sample_df)


class TestNormalizeTypes:
    def test_converts_numeric_strings(self):
        df = pd.DataFrame({"val": ["1", "2", "3", "4"]})
        result = normalize_types(df)
        assert pd.api.types.is_numeric_dtype(result["val"])

    def test_preserves_text(self):
        df = pd.DataFrame({"name": ["Alice", "Bob", "Carol"]})
        result = normalize_types(df)
        assert result["name"].dtype == object

    def test_preserves_existing_numeric(self, sample_df):
        result = normalize_types(sample_df)
        assert pd.api.types.is_numeric_dtype(result["age"])


class TestCleanDataframe:
    def test_full_pipeline(self, dirty_df):
        result = clean_dataframe(dirty_df)
        assert "data" in result
        assert "report" in result
        assert result["report"]["final_rows"] <= result["report"]["original_rows"]

    def test_no_operations(self, sample_df):
        result = clean_dataframe(
            sample_df,
            deduplicate=False,
            strip=False,
            missing_strategy="none",
            normalize=False,
        )
        assert len(result["data"]) == len(sample_df)

    def test_report_contains_stats(self, dirty_df):
        result = clean_dataframe(dirty_df, missing_strategy="drop")
        report = result["report"]
        assert "original_rows" in report
        assert "final_rows" in report
        assert "duplicates_removed" in report
