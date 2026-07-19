"""Render the real committed-sample report's Plotly risk chart for the README."""

from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go

from dataset_doppler.domain.drift import compare_profiles
from dataset_doppler.services.analyze import profile_dataset


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    data = root / "examples" / "data"
    report = compare_profiles(
        profile_dataset(data / "customer_v1.csv", "customer-v1"),
        profile_dataset(data / "customer_v2.csv", "customer-v2"),
    )
    fields = sorted(report.field_drifts, key=lambda item: item.column)
    signals = [
        max(item.psi or 0.0, item.js_divergence or 0.0, abs(item.null_rate_delta))
        for item in fields
    ]
    chart = go.Figure(go.Bar(x=[item.column for item in fields], y=signals, marker_color="#ef553b"))
    chart.update_layout(
        title="Dataset Doppler — customer v1 → v2 risk signal",
        xaxis_title="Field",
        yaxis_title="Maximum drift signal",
        template="plotly_white",
    )
    destination = root / "docs" / "assets" / "demo-report.svg"
    destination.parent.mkdir(parents=True, exist_ok=True)
    chart.write_image(destination, format="svg", width=1100, height=500)
    print(destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
