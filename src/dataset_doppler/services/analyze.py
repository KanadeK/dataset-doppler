"""Use cases exposed to command-line and UI adapters."""

from __future__ import annotations

from pathlib import Path

from dataset_doppler.adapters.files import read_dataset
from dataset_doppler.domain.drift import compare_profiles
from dataset_doppler.domain.models import DatasetProfile, DriftReport
from dataset_doppler.domain.profile import profile_frame


def profile_dataset(path: str | Path, version: str) -> DatasetProfile:
    source = Path(path)
    return profile_frame(read_dataset(source), version=version, source=str(source))


def compare_datasets(
    baseline_path: str | Path,
    candidate_path: str | Path,
    baseline_version: str = "baseline",
    candidate_version: str = "candidate",
) -> DriftReport:
    return compare_profiles(
        profile_dataset(baseline_path, baseline_version),
        profile_dataset(candidate_path, candidate_version),
    )
