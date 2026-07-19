# Competitor scan — 2026-07-19

Account precheck used `gh auth status` and `gh api user`: **KanadeK** (GitHub ID 121669563). Exact-name search for `"Dataset Doppler"` returned no results; `KanadeK/dataset-doppler` did not exist. A sampled public-repository scan found no active project with the same name and highly isomorphic version-to-version/static-report MVP.

| Project | Stars | Updated (UTC) | Main overlap | Difference |
|---|---:|---|---|---|
| [Evidently](https://github.com/evidentlyai/evidently) | 7,706 | 2026-07-19 | data/ML drift metrics | Broad observability; Doppler is local version-pair handoff. |
| [Great Expectations](https://github.com/fivetran/great_expectations) | 11,653 | 2026-07-19 | data quality | Contract/expectation system, not profile-to-profile visual diff. |
| [whylogs](https://github.com/whylabs/whylogs) | 2,828 | 2026-07-18 | profile logging | Telemetry/logging orientation versus static comparison. |
| [fg-data-profiling](https://github.com/Data-Centric-AI-Community/fg-data-profiling) | 13,646 | 2026-07-19 | profiling | Exploratory profile; no focused time-pair drift report. |
| [DataProfiler](https://github.com/capitalone/DataProfiler) | 1,570 | 2026-07-17 | schema/statistics | General profiler without Doppler's report workflow. |
| [TensorFlow Data Validation](https://github.com/tensorflow/data-validation) | 782 | 2026-07-12 | validation/statistics | TensorFlow ecosystem and validation focus. |
| [OpenMetadata](https://github.com/open-metadata/OpenMetadata) | 14,500 | 2026-07-19 | trusted data metadata | Full catalog/context platform. |
| [Soda Core](https://github.com/sodadata/soda-core) | 2,394 | 2026-07-19 | data contracts | Check/contract engine instead of offline visual version diff. |
| [DataHub](https://github.com/datahub-project/datahub) | 12,297 | 2026-07-19 | data context | Enterprise context platform. |
| [Deequ](https://github.com/awslabs/deequ) | 3,635 | 2026-07-19 | data quality metrics | Spark-based quality unit tests. |

The resulting differentiation is intentionally narrow: deterministic CSV/Parquet version profiles, explainable PSI/JS/null/schema results, and a self-contained static HTML artifact. This is a sample, not a claim of global uniqueness.
