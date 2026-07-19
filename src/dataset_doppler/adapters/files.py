"""Filesystem adapter for CSV, Parquet and persisted profiles."""

from __future__ import annotations

from pathlib import Path

import polars as pl

from dataset_doppler.domain.models import DatasetProfile

SUPPORTED_SUFFIXES = {".csv", ".parquet", ".pq"}


def read_dataset(path: str | Path) -> pl.DataFrame:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"dataset does not exist: {file_path}")
    if file_path.suffix.lower() == ".csv":
        return pl.read_csv(file_path)
    if file_path.suffix.lower() in {".parquet", ".pq"}:
        return pl.read_parquet(file_path)
    raise ValueError(f"unsupported dataset format {file_path.suffix!r}; use CSV or Parquet")


def save_profile(profile: DatasetProfile, path: str | Path) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(profile.model_dump_json(indent=2), encoding="utf-8")
    return destination


def load_profile(path: str | Path) -> DatasetProfile:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"profile does not exist: {file_path}")
    return DatasetProfile.model_validate_json(file_path.read_text(encoding="utf-8"))
