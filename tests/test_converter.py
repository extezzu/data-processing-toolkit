"""Tests for the format conversion module."""

import json

import click
import pandas as pd
import pytest

from toolkit.converter import convert_file


class TestConvertFile:
    def test_csv_to_json(self, tmp_csv, tmp_path):
        output = tmp_path / "output.json"
        count = convert_file(tmp_csv, output)
        assert output.exists()
        assert count == 5

        with open(output) as f:
            data = json.load(f)
        assert len(data) == 5

    def test_csv_to_xlsx(self, tmp_csv, tmp_path):
        output = tmp_path / "output.xlsx"
        count = convert_file(tmp_csv, output)
        assert output.exists()
        assert count == 5

        result = pd.read_excel(output)
        assert len(result) == 5

    def test_json_to_csv(self, tmp_path, sample_df):
        json_path = tmp_path / "input.json"
        sample_df.to_json(json_path, orient="records", indent=2)

        output = tmp_path / "output.csv"
        count = convert_file(json_path, output)
        assert output.exists()
        assert count == 5

    def test_xlsx_to_csv(self, tmp_path, sample_df):
        xlsx_path = tmp_path / "input.xlsx"
        sample_df.to_excel(xlsx_path, index=False, engine="openpyxl")

        output = tmp_path / "output.csv"
        count = convert_file(xlsx_path, output)
        assert output.exists()
        assert count == 5

    def test_preserves_data(self, tmp_csv, tmp_path):
        json_path = tmp_path / "intermediate.json"
        csv_path = tmp_path / "roundtrip.csv"

        convert_file(tmp_csv, json_path)
        convert_file(json_path, csv_path)

        original = pd.read_csv(tmp_csv)
        roundtrip = pd.read_csv(csv_path)
        pd.testing.assert_frame_equal(original, roundtrip)

    def test_nonexistent_input(self, tmp_path):
        with pytest.raises(click.BadParameter, match="File not found"):
            convert_file(tmp_path / "nonexistent.csv", tmp_path / "out.json")

    def test_unsupported_format(self, tmp_csv, tmp_path):
        with pytest.raises(click.BadParameter, match="Unsupported"):
            convert_file(tmp_csv, tmp_path / "out.txt")
