from __future__ import annotations

from pathlib import Path

import polars as pl
import pytest

from dataset_doppler.adapters.duckdb import profile_query
from dataset_doppler.adapters.files import load_profile, read_dataset, save_profile
from dataset_doppler.adapters.reports import export_html, export_json
from dataset_doppler.domain.drift import compare_profiles
from dataset_doppler.domain.profile import profile_frame


def test_csv_parquet_profile_persistence_and_report_exports(tmp_path: Path) -> None:
    frame = pl.DataFrame({"number": [1, 2, 3], "segment": ["a", "b", "b"]})
    csv_path, parquet_path = tmp_path / "input.csv", tmp_path / "input.parquet"
    frame.write_csv(csv_path)
    frame.write_parquet(parquet_path)
    assert read_dataset(csv_path).equals(frame)
    assert read_dataset(parquet_path).equals(frame)
    before = profile_frame(frame, "v1")
    after = profile_frame(pl.DataFrame({"number": [9, 10, 11], "segment": ["b", "b", "b"]}), "v2")
    saved = save_profile(before, tmp_path / "profile.json")
    assert load_profile(saved) == before
    report = compare_profiles(before, after)
    json_output = export_json(report, tmp_path / "report.json")
    html_output = export_html(report, tmp_path / "report.html")
    assert '"baseline": "v1"' in json_output.read_text(encoding="utf-8")
    html = html_output.read_text(encoding="utf-8")
    assert "plotly" in html.lower() and "Field comparison" in html


def test_file_and_duckdb_failures_are_explicit(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        read_dataset(tmp_path / "missing.csv")
    unsupported = tmp_path / "data.txt"
    unsupported.write_text("not a dataset", encoding="utf-8")
    with pytest.raises(ValueError, match="unsupported"):
        read_dataset(unsupported)
    profile = profile_query("SELECT 1 AS value", "query-v1")
    assert profile.column_map["value"].unique_count == 1
    with pytest.raises(ValueError, match="read-only"):
        profile_query("CREATE TABLE x(value INTEGER)", "bad")
