"""Tests for the row filtering module."""

import click
import pytest

from toolkit.filters import (
    apply_filter,
    filter_comparison,
    filter_contains,
    filter_equals,
    filter_not_equals,
)


class TestFilterEquals:
    def test_string_match(self, sample_df):
        result = filter_equals(sample_df, "city", "London")
        assert len(result) == 1
        assert result.iloc[0]["name"] == "Bob"

    def test_numeric_match(self, sample_df):
        result = filter_equals(sample_df, "age", "30")
        assert len(result) == 1

    def test_no_match(self, sample_df):
        result = filter_equals(sample_df, "city", "Mars")
        assert len(result) == 0


class TestFilterNotEquals:
    def test_excludes_value(self, sample_df):
        result = filter_not_equals(sample_df, "city", "London")
        assert len(result) == 4
        assert "London" not in result["city"].values


class TestFilterContains:
    def test_substring_match(self, sample_df):
        result = filter_contains(sample_df, "city", "ew")
        assert len(result) == 1
        assert result.iloc[0]["city"] == "New York"

    def test_case_insensitive(self, sample_df):
        result = filter_contains(sample_df, "city", "LONDON")
        assert len(result) == 1

    def test_no_match(self, sample_df):
        result = filter_contains(sample_df, "city", "xyz")
        assert len(result) == 0


class TestFilterComparison:
    def test_greater_than(self, sample_df):
        result = filter_comparison(sample_df, "age", "gt", "30")
        assert all(result["age"] > 30)

    def test_less_than(self, sample_df):
        result = filter_comparison(sample_df, "age", "lt", "30")
        assert all(result["age"] < 30)

    def test_greater_equal(self, sample_df):
        result = filter_comparison(sample_df, "age", "ge", "30")
        assert all(result["age"] >= 30)

    def test_less_equal(self, sample_df):
        result = filter_comparison(sample_df, "age", "le", "30")
        assert all(result["age"] <= 30)

    def test_non_numeric_value(self, sample_df):
        with pytest.raises(ValueError, match="not numeric"):
            filter_comparison(sample_df, "age", "gt", "abc")

    def test_invalid_operator(self, sample_df):
        with pytest.raises(ValueError, match="Invalid operator"):
            filter_comparison(sample_df, "age", "bad", "30")


class TestApplyFilter:
    def test_dispatch_eq(self, sample_df):
        result = apply_filter(sample_df, "city", "eq", "London")
        assert len(result) == 1

    def test_dispatch_contains(self, sample_df):
        result = apply_filter(sample_df, "name", "contains", "ali")
        assert len(result) == 1

    def test_dispatch_gt(self, sample_df):
        result = apply_filter(sample_df, "score", "gt", "90")
        assert all(result["score"] > 90)

    def test_invalid_condition(self, sample_df):
        with pytest.raises(ValueError, match="Unknown condition"):
            apply_filter(sample_df, "age", "invalid", "30")

    def test_missing_column(self, sample_df):
        with pytest.raises(click.BadParameter, match="not found"):
            apply_filter(sample_df, "nonexistent", "eq", "val")
