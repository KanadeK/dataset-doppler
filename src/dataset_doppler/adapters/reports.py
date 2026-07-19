"""Static report exporters. The HTML embeds Plotly and runs without a server."""

from __future__ import annotations

from html import escape
from pathlib import Path
from typing import cast

import plotly.graph_objects as go  # type: ignore[import-untyped]

from dataset_doppler.domain.models import DriftReport


def export_json(report: DriftReport, path: str | Path) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(report.model_dump_json(indent=2), encoding="utf-8")
    return destination


def _risk_figure(report: DriftReport) -> str:
    fields = sorted(
        report.field_drifts, key=lambda item: (item.severity, item.column), reverse=True
    )
    values = [
        max(item.psi or 0.0, item.js_divergence or 0.0, abs(item.null_rate_delta))
        for item in fields
    ]
    figure = go.Figure(go.Bar(x=[item.column for item in fields], y=values, marker_color="#ef553b"))
    figure.update_layout(
        title="Field risk signal", xaxis_title="Field", yaxis_title="Maximum drift signal"
    )
    return cast(str, figure.to_html(full_html=False, include_plotlyjs="inline"))


def export_html(report: DriftReport, path: str | Path) -> Path:
    """Write a self-contained visual report with no remote assets or backend."""
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    rows = "".join(
        "<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
            escape(item.column),
            escape(item.severity),
            "—" if item.psi is None else f"{item.psi:.4f}",
            "—" if item.js_divergence is None else f"{item.js_divergence:.4f}",
            escape("; ".join(item.reasons) or "No material change"),
        )
        for item in report.field_drifts
    )
    changes = (
        "".join(
            f"<li><strong>{escape(change.column)}</strong>: "
            f"{escape(change.change)} ({escape(str(change.before))} "
            f"→ {escape(str(change.after))})</li>"
            for change in report.schema_changes
        )
        or "<li>No schema changes</li>"
    )
    html = f"""<!doctype html>
<html lang=\"en\"><head><meta charset=\"utf-8\"><title>Dataset Doppler report</title>
<style>
body{{font-family:system-ui,sans-serif;margin:2rem;color:#172033}}
table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #d8dee9;padding:.55rem;text-align:left}}
th{{background:#eef3f9}}.note{{color:#52616b}}
</style></head>
<body><h1>Dataset Doppler</h1>
<p class=\"note\">{escape(report.baseline)} → {escape(report.candidate)}
· static report generated {report.generated_at.isoformat()}</p>
<h2>Schema changes</h2><ul>{changes}</ul><h2>Risk signal</h2>{_risk_figure(report)}
<h2>Field comparison</h2><table><thead><tr><th>Field</th><th>Severity</th>
<th>PSI</th><th>JS divergence</th><th>Explanation</th></tr></thead>
<tbody>{rows}</tbody></table></body></html>"""
    destination.write_text(html, encoding="utf-8")
    return destination
