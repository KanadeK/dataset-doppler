"""Explainable, dependency-free drift measures over stored profiles."""

from __future__ import annotations

from math import log, log2

from dataset_doppler.domain.models import (
    ColumnProfile,
    DatasetProfile,
    DriftReport,
    FieldDrift,
    SchemaChange,
)

EPSILON = 1e-6


def jensen_shannon(left: dict[str, int], right: dict[str, int]) -> float:
    """Return JS divergence in bits for two count dictionaries."""
    keys = set(left) | set(right)
    left_total, right_total = sum(left.values()), sum(right.values())
    if not keys or left_total == 0 or right_total == 0:
        return 0.0
    result = 0.0
    for key in keys:
        p, q = left.get(key, 0) / left_total, right.get(key, 0) / right_total
        midpoint = (p + q) / 2
        if p:
            result += 0.5 * p * log2(p / midpoint)
        if q:
            result += 0.5 * q * log2(q / midpoint)
    return result


def _mass_in_interval(column: ColumnProfile, lower: float, upper: float, last: bool) -> float:
    total = column.non_null_count
    if total == 0:
        return 0.0
    overlap = 0.0
    for item in column.histogram:
        if item.lower == item.upper:
            if lower <= item.lower <= upper:
                overlap += item.count
            continue
        start, end = max(lower, item.lower), min(upper, item.upper)
        if end > start or (last and end == start == upper):
            overlap += item.count * max(0.0, end - start) / (item.upper - item.lower)
    return overlap / total


def population_stability_index(left: ColumnProfile, right: ColumnProfile) -> float:
    """Approximate PSI by rebucketing persisted numeric histograms to a common range."""
    if not left.histogram or not right.histogram:
        return 0.0
    minimum = min(item.lower for item in [*left.histogram, *right.histogram])
    maximum = max(item.upper for item in [*left.histogram, *right.histogram])
    if minimum == maximum:
        return 0.0
    width = (maximum - minimum) / 10
    psi = 0.0
    for index in range(10):
        lower = minimum + index * width
        upper = maximum if index == 9 else lower + width
        p = max(_mass_in_interval(left, lower, upper, index == 9), EPSILON)
        q = max(_mass_in_interval(right, lower, upper, index == 9), EPSILON)
        psi += (q - p) * log(q / p)
    return psi


def _severity(
    psi: float | None, js: float | None, null_delta: float, unique_delta: float
) -> tuple[str, list[str]]:
    reasons: list[str] = []
    score = 0
    if psi is not None and psi >= 0.25:
        score += 2
        reasons.append(f"PSI {psi:.3f} is high")
    elif psi is not None and psi >= 0.1:
        score += 1
        reasons.append(f"PSI {psi:.3f} indicates moderate drift")
    if js is not None and js >= 0.2:
        score += 2
        reasons.append(f"JS divergence {js:.3f} is high")
    elif js is not None and js >= 0.05:
        score += 1
        reasons.append(f"JS divergence {js:.3f} changed")
    if abs(null_delta) >= 0.1:
        score += 2
        reasons.append(f"null rate changed by {null_delta:+.1%}")
    elif abs(null_delta) >= 0.03:
        score += 1
        reasons.append(f"null rate changed by {null_delta:+.1%}")
    if abs(unique_delta) >= 0.2:
        score += 1
        reasons.append(f"unique rate changed by {unique_delta:+.1%}")
    return (
        "critical" if score >= 4 else "high" if score >= 2 else "medium" if score else "low"
    ), reasons


def compare_profiles(baseline: DatasetProfile, candidate: DatasetProfile) -> DriftReport:
    """Compare two profiles, reporting schema changes and per-column risk."""
    before, after = baseline.column_map, candidate.column_map
    schema_changes: list[SchemaChange] = []
    for name in sorted(before.keys() - after.keys()):
        schema_changes.append(
            SchemaChange(column=name, change="removed", before=before[name].dtype)
        )
    for name in sorted(after.keys() - before.keys()):
        schema_changes.append(SchemaChange(column=name, change="added", after=after[name].dtype))
    drifts: list[FieldDrift] = []
    for name in sorted(before.keys() & after.keys()):
        old, new = before[name], after[name]
        if old.dtype != new.dtype:
            schema_changes.append(
                SchemaChange(column=name, change="type_changed", before=old.dtype, after=new.dtype)
            )
            continue
        psi = population_stability_index(old, new) if old.kind == "numeric" else None
        js = (
            jensen_shannon(old.categories, new.categories)
            if old.categories or new.categories
            else None
        )
        null_delta = new.null_rate - old.null_rate
        old_unique = old.unique_count / old.rows if old.rows else 0.0
        new_unique = new.unique_count / new.rows if new.rows else 0.0
        severity, reasons = _severity(psi, js, null_delta, new_unique - old_unique)
        drifts.append(
            FieldDrift(
                column=name,
                psi=psi,
                js_divergence=js,
                null_rate_delta=null_delta,
                unique_rate_delta=new_unique - old_unique,
                severity=severity,
                reasons=reasons,
            )
        )
    return DriftReport(
        baseline=baseline.version,
        candidate=candidate.version,
        schema_changes=schema_changes,
        field_drifts=drifts,
    )
