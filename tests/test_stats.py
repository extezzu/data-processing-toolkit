"""Tests for the statistics module."""

import json

import pandas as pd

from toolkit.stats import export_stats_report, generate_summary, print_stats_report


class TestGenerateSummary:
    def test_basic_summary(self, sample_df):
        stats = generate_summary(sample_df)
        assert stats["shape"]["rows"] == 5
        assert stats["shape"]["columns"] == 5
        assert stats["missing_total"] == 0
        assert stats["duplicate_rows"] == 0
        assert stats["memory_usage"] > 0

    def test_column_info(self, sample_df):
        stats = generate_summary(sample_df)
        columns = stats["columns"]
        assert len(columns) == 5

        age_col = next(c for c in columns if c["name"] == "age")
        assert age_col["non_null"] == 5
        assert age_col["null_count"] == 0
        assert "mean" in age_col

    def test_numeric_stats(self, sample_df):
        stats = generate_summary(sample_df)
        score_col = next(c for c in stats["columns"] if c["name"] == "score")
        assert score_col["mean"] is not None
        assert score_col["min"] is not None
        assert score_col["max"] is not None

    def test_with_missing_values(self, dirty_df):
        stats = generate_summary(dirty_df)
        assert stats["missing_total"] > 0

    def test_with_duplicates(self, dirty_df):
        stats = generate_summary(dirty_df)
        assert stats["duplicate_rows"] >= 1

    def test_empty_dataframe(self):
        df = pd.DataFrame({"a": pd.Series([], dtype="int64")})
        stats = generate_summary(df)
        assert stats["shape"]["rows"] == 0

    def test_string_only_columns(self):
        df = pd.DataFrame({"name": ["a", "b", "c"], "city": ["x", "y", "z"]})
        stats = generate_summary(df)
        for col in stats["columns"]:
            assert "mean" not in col


class TestPrintStatsReport:
    def test_prints_without_error(self, sample_df):
        stats = generate_summary(sample_df)
        print_stats_report(stats)

    def test_prints_with_missing(self, dirty_df):
        stats = generate_summary(dirty_df)
        print_stats_report(stats)


class TestExportStatsReport:
    def test_exports_json(self, sample_df, tmp_path):
        stats = generate_summary(sample_df)
        output = tmp_path / "report.json"
        export_stats_report(stats, output)

        assert output.exists()
        with open(output) as f:
            data = json.load(f)
        assert "shape" in data
        assert "columns" in data

    def test_creates_parent_dirs(self, sample_df, tmp_path):
        stats = generate_summary(sample_df)
        output = tmp_path / "subdir" / "report.json"
        export_stats_report(stats, output)
        assert output.exists()
