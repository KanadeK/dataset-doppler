from __future__ import annotations

import polars as pl

from dataset_doppler.domain.drift import (
    compare_profiles,
    jensen_shannon,
    population_stability_index,
)
from dataset_doppler.domain.profile import profile_frame


def _profiles():  # type: ignore[no-untyped-def]
    before = profile_frame(
        pl.DataFrame(
            {
                "id": [1, 2, 3, 4],
                "segment": ["a", "a", "a", "b"],
                "amount": [1.0, 2.0, 3.0, 4.0],
                "gone": [True, False, True, False],
            }
        ),
        "v1",
    )
    after = profile_frame(
        pl.DataFrame(
            {
                "id": ["1", "2", "3", "4"],
                "segment": ["b", "b", "b", "b"],
                "amount": [90.0, 100.0, 110.0, 120.0],
                "new": ["x", "x", "y", "y"],
            }
        ),
        "v2",
    )
    return before, after


def test_compare_finds_schema_and_statistical_drift() -> None:
    before, after = _profiles()
    report = compare_profiles(before, after)
    changes = {(item.column, item.change) for item in report.schema_changes}
    assert {("gone", "removed"), ("new", "added"), ("id", "type_changed")} <= changes
    fields = {item.column: item for item in report.field_drifts}
    assert fields["amount"].psi is not None and fields["amount"].psi > 0.25
    assert fields["segment"].js_divergence is not None and fields["segment"].js_divergence > 0.2
    assert fields["segment"].severity in {"high", "critical"}


def test_identical_copy_has_zero_false_positive() -> None:
    original = profile_frame(pl.DataFrame({"value": [1, 2, 3], "kind": ["a", "b", "a"]}), "v1")
    report = compare_profiles(original, original.model_copy(update={"version": "copy"}))
    assert report.schema_changes == []
    assert all(item.severity == "low" for item in report.field_drifts)
    assert all(
        (item.psi or 0) == 0 and (item.js_divergence or 0) == 0 for item in report.field_drifts
    )


def test_divergences_handle_empty_distributions() -> None:
    before = profile_frame(pl.DataFrame({"number": [None, None]}), "v1")
    after = profile_frame(pl.DataFrame({"number": [None, None]}), "v2")
    assert jensen_shannon({}, {}) == 0
    assert population_stability_index(before.column_map["number"], after.column_map["number"]) == 0
