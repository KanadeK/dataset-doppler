"""A Streamlit UI that invokes the same real profiling services as the CLI."""

from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as st
from streamlit.runtime.uploaded_file_manager import UploadedFile

from dataset_doppler.domain.drift import compare_profiles
from dataset_doppler.services.analyze import profile_dataset


def _save_upload(uploaded: UploadedFile, directory: Path) -> Path:
    destination = directory / str(uploaded.name)
    destination.write_bytes(uploaded.getvalue())
    return destination


def run() -> None:
    st.set_page_config(page_title="Dataset Doppler", layout="wide")
    st.title("Dataset Doppler")
    st.caption(
        "Compare CSV or Parquet versions locally. Uploaded data is processed only for this session."
    )
    baseline = st.file_uploader("Baseline version", type=["csv", "parquet", "pq"], key="baseline")
    candidate = st.file_uploader(
        "Candidate version", type=["csv", "parquet", "pq"], key="candidate"
    )
    if baseline and candidate and st.button("Analyze versions", type="primary"):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            before = profile_dataset(_save_upload(baseline, folder), "baseline")
            after = profile_dataset(_save_upload(candidate, folder), "candidate")
            report = compare_profiles(before, after)
        st.metric("High-risk fields", len(report.high_risk_fields))
        st.subheader("Schema changes")
        st.dataframe(
            [change.model_dump() for change in report.schema_changes], use_container_width=True
        )
        st.subheader("Field drift")
        st.dataframe(
            [field.model_dump() for field in report.field_drifts], use_container_width=True
        )


if __name__ == "__main__":
    run()
