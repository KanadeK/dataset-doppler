"""Serializable domain records; they deliberately contain no raw rows."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum

from pydantic import BaseModel, Field, field_validator


class ColumnKind(StrEnum):
    NUMERIC = "numeric"
    CATEGORICAL = "categorical"
    TEMPORAL = "temporal"
    BOOLEAN = "boolean"
    OTHER = "other"


class HistogramBin(BaseModel):
    lower: float
    upper: float
    count: int = Field(ge=0)


class ColumnProfile(BaseModel):
    name: str
    dtype: str
    kind: ColumnKind
    rows: int = Field(ge=0)
    null_count: int = Field(ge=0)
    unique_count: int = Field(ge=0)
    categories: dict[str, int] = Field(default_factory=dict)
    histogram: list[HistogramBin] = Field(default_factory=list)
    mean: float | None = None
    minimum: float | None = None
    maximum: float | None = None

    @property
    def null_rate(self) -> float:
        return self.null_count / self.rows if self.rows else 0.0

    @property
    def non_null_count(self) -> int:
        return self.rows - self.null_count

    @field_validator("categories")
    @classmethod
    def non_negative_categories(cls, value: dict[str, int]) -> dict[str, int]:
        if any(count < 0 for count in value.values()):
            raise ValueError("category counts must be non-negative")
        return value


class DatasetProfile(BaseModel):
    version: str
    source: str
    row_count: int = Field(ge=0)
    columns: list[ColumnProfile]
    profiled_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @property
    def column_map(self) -> dict[str, ColumnProfile]:
        return {column.name: column for column in self.columns}


class SchemaChange(BaseModel):
    column: str
    change: str
    before: str | None = None
    after: str | None = None


class FieldDrift(BaseModel):
    column: str
    psi: float | None = None
    js_divergence: float | None = None
    null_rate_delta: float = 0.0
    unique_rate_delta: float = 0.0
    severity: str
    reasons: list[str] = Field(default_factory=list)


class DriftReport(BaseModel):
    baseline: str
    candidate: str
    generated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    schema_changes: list[SchemaChange] = Field(default_factory=list)
    field_drifts: list[FieldDrift] = Field(default_factory=list)

    @property
    def high_risk_fields(self) -> list[FieldDrift]:
        return [item for item in self.field_drifts if item.severity in {"high", "critical"}]
