from __future__ import annotations

from pathlib import Path

import polars as pl

from dataset_doppler.cli import main


def test_cli_profiles_and_compares_real_csv_files(tmp_path: Path, capsys) -> None:
    first, second = tmp_path / "v1.csv", tmp_path / "v2.csv"
    pl.DataFrame({"score": [1, 2, 3], "segment": ["a", "a", "b"]}).write_csv(first)
    pl.DataFrame(
        {"score": [8, 9, 10], "segment": ["b", "b", "b"], "new_field": [1, 1, 1]}
    ).write_csv(second)
    first_profile, second_profile = tmp_path / "v1.json", tmp_path / "v2.json"
    assert main(["profile", str(first), "--version", "v1", "--output", str(first_profile)]) == 0
    assert main(["profile", str(second), "--version", "v2", "--output", str(second_profile)]) == 0
    report_json, report_html = tmp_path / "report.json", tmp_path / "report.html"
    assert (
        main(
            [
                "compare",
                str(first_profile),
                str(second_profile),
                "--json",
                str(report_json),
                "--html",
                str(report_html),
            ]
        )
        == 0
    )
    assert "new_field" in report_json.read_text(encoding="utf-8")
    assert "Dataset Doppler" in report_html.read_text(encoding="utf-8")
    assert str(report_html) in capsys.readouterr().out
