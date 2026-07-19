"""Dataset profiling implementation built on Polars."""

from __future__ import annotations

import re
from typing import cast

import polars as pl

from dataset_doppler.domain.models import ColumnKind, ColumnProfile, DatasetProfile, HistogramBin

HISTOGRAM_BINS = 10
MAX_CATEGORIES = 50
SENSITIVE_NAME = re.compile(r"(?:password|passwd|secret|token|api[_-]?key|ssn)", re.IGNORECASE)


def classify_dtype(dtype: pl.DataType) -> ColumnKind:
    if dtype.is_numeric():
        return ColumnKind.NUMERIC
    if dtype == pl.Boolean:
        return ColumnKind.BOOLEAN
    if dtype.is_temporal():
        return ColumnKind.TEMPORAL
    if dtype in {pl.String, pl.Categorical, pl.Enum}:
        return ColumnKind.CATEGORICAL
    return ColumnKind.OTHER


def _histogram(
    series: pl.Series,
) -> tuple[list[HistogramBin], float | None, float | None, float | None]:
    clean = (
        series.drop_nulls()
        .cast(pl.Float64)
        .filter(series.drop_nulls().cast(pl.Float64).is_finite())
    )
    if clean.len() == 0:
        return [], None, None, None
    minimum = float(cast(float, clean.min()))
    maximum = float(cast(float, clean.max()))
    mean = float(cast(float, clean.mean()))
    if minimum == maximum:
        return (
            [HistogramBin(lower=minimum, upper=maximum, count=clean.len())],
            mean,
            minimum,
            maximum,
        )
    width = (maximum - minimum) / HISTOGRAM_BINS
    bins: list[HistogramBin] = []
    for index in range(HISTOGRAM_BINS):
        lower = minimum + index * width
        upper = maximum if index == HISTOGRAM_BINS - 1 else minimum + (index + 1) * width
        count = clean.filter(
            (clean >= lower)
            & ((clean <= upper) if index == HISTOGRAM_BINS - 1 else (clean < upper))
        ).len()
        bins.append(HistogramBin(lower=lower, upper=upper, count=count))
    return bins, mean, minimum, maximum


def _categories(series: pl.Series) -> dict[str, int]:
    values = series.drop_nulls().cast(pl.String)
    counts = values.value_counts(sort=True).head(MAX_CATEGORIES)
    return {str(row[0]): int(row[1]) for row in counts.iter_rows()}


def is_sensitive_column(name: str) -> bool:
    """Identify direct-secret fields whose category labels must not be persisted."""
    return bool(SENSITIVE_NAME.search(name))


def profile_frame(frame: pl.DataFrame, version: str, source: str = "memory") -> DatasetProfile:
    """Return a compact profile suitable for JSON persistence and comparison."""
    columns: list[ColumnProfile] = []
    for name, dtype in frame.schema.items():
        series = frame.get_column(name)
        kind = classify_dtype(dtype)
        histogram: list[HistogramBin] = []
        mean = minimum = maximum = None
        categories: dict[str, int] = {}
        if kind == ColumnKind.NUMERIC:
            histogram, mean, minimum, maximum = _histogram(series)
        elif kind in {ColumnKind.CATEGORICAL, ColumnKind.BOOLEAN, ColumnKind.TEMPORAL}:
            categories = (
                {"<redacted>": series.len() - series.null_count()}
                if is_sensitive_column(name)
                else _categories(series)
            )
        columns.append(
            ColumnProfile(
                name=name,
                dtype=str(dtype),
                kind=kind,
                rows=frame.height,
                null_count=series.null_count(),
                unique_count=series.n_unique(),
                categories=categories,
                histogram=histogram,
                mean=mean,
                minimum=minimum,
                maximum=maximum,
            )
        )
    return DatasetProfile(version=version, source=source, row_count=frame.height, columns=columns)
