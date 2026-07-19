"""Read-only DuckDB query adapter for local analytical sources."""

from __future__ import annotations

from pathlib import Path

import duckdb

from dataset_doppler.domain.models import DatasetProfile
from dataset_doppler.domain.profile import profile_frame


def profile_query(query: str, version: str, database: str | Path = ":memory:") -> DatasetProfile:
    """Profile a SELECT query without allowing mutating SQL statements."""
    if not query.lstrip().lower().startswith(("select", "with")):
        raise ValueError("only read-only SELECT or WITH queries are permitted")
    connection = duckdb.connect(str(database), read_only=str(database) != ":memory:")
    try:
        return profile_frame(
            connection.execute(query).pl(), version=version, source=f"duckdb:{database}"
        )
    finally:
        connection.close()
