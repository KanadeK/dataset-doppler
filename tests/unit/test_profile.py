from __future__ import annotations

import polars as pl
import pytest

from dataset_doppler.domain.models import ColumnKind
from dataset_doppler.domain.profile import is_sensitive_column, profile_frame


def test_profile_collects_schema_aggregates_and_numeric_histogram() -> None:
    profile = profile_frame(
        pl.DataFrame(
            {
                "age": [20, 30, None, 50],
                "plan": ["free", "pro", "pro", None],
                "flag": [True, False, True, None],
            }
        ),
        version="v1",
    )
    columns = profile.column_map
    assert profile.row_count == 4
    assert columns["age"].kind == ColumnKind.NUMERIC
    assert columns["age"].null_rate == 0.25
    assert sum(item.count for item in columns["age"].histogram) == 3
    assert columns["plan"].categories == {"pro": 2, "free": 1}
    assert columns["flag"].kind == ColumnKind.BOOLEAN


def test_sensitive_categories_are_redacted() -> None:
    profile = profile_frame(pl.DataFrame({"api_key": ["very-secret", "also-secret"]}), version="v1")
    encoded = profile.model_dump_json()
    assert profile.column_map["api_key"].categories == {"<redacted>": 2}
    assert "very-secret" not in encoded
    assert is_sensitive_column("PASSWORD_HASH")
    assert not is_sensitive_column("segment")


def test_profile_rejects_negative_category_count() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        from dataset_doppler.domain.models import ColumnProfile

        ColumnProfile(
            name="x",
            dtype="String",
            kind="categorical",
            rows=1,
            null_count=0,
            unique_count=1,
            categories={"x": -1},
        )
