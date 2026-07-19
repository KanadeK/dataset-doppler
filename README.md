# Dataset Doppler

[![CI](https://github.com/KanadeK/dataset-doppler/actions/workflows/ci.yml/badge.svg)](https://github.com/KanadeK/dataset-doppler/actions/workflows/ci.yml) [![License](https://img.shields.io/github/license/KanadeK/dataset-doppler)](LICENSE) [![Release](https://img.shields.io/github/v/release/KanadeK/dataset-doppler)](https://github.com/KanadeK/dataset-doppler/releases)

**Dataset Doppler makes dataset-version change visible:** profile local CSV/Parquet files, compare their schema and distributions, then open a self-contained HTML report. Current status: **v0.1.0**.

![Generated sample risk chart](docs/assets/demo-report.svg)

- Detect schema, missingness, uniqueness, categorical JS divergence, and numeric PSI drift.
- Work fully offline with compact profiles; no raw rows are retained in reports.
- Export JSON and a server-free, self-contained Plotly HTML report.

## Quick start

```bash
python -m pip install -e '.[dev]'
python scripts/generate_sample_data.py
python scripts/demo.py
# Open reports/customer_v1_to_v2.html locally
```

Or use the CLI:

```bash
dataset-doppler profile examples/data/customer_v1.csv --version v1 --output reports/v1.json
dataset-doppler profile examples/data/customer_v2.csv --version v2 --output reports/v2.json
dataset-doppler compare reports/v1.json reports/v2.json --json reports/drift.json --html reports/drift.html
streamlit run src/dataset_doppler/ui/app.py
```

The included `customer_v1 → customer_v2` example reports an added `region`, removed `email_opt_in`, changed `customer_id` type, category drift, numeric PSI drift, and increased age null rate.

## What it does—and does not do

Dataset Doppler profiles multiple file versions, records a version timeline through the generated profile timestamps, ranks risky fields, and writes shareable reports. It is not a data catalog, a streaming monitor, a statistical causal-analysis tool, or a replacement for validation contracts.

The core is pure, testable logic in `domain/`; file, DuckDB, report, CLI, and Streamlit concerns are adapters. See [architecture](docs/ARCHITECTURE.md).

## Privacy and security

Files are processed locally. Reports store aggregate distributions, not raw rows. Direct-secret column names such as `api_key`, `token`, and `password` have category labels redacted. Do not upload or share a report unless its aggregate metadata is appropriate for the audience. See [privacy and security](docs/PRIVACY_AND_SECURITY.md).

## Development and quality

```bash
make verify
make demo
make package
make release-check
```

On systems without `make`, run `python scripts/verify.py`, `python scripts/demo.py`, `python scripts/package_release.py`, and `python scripts/release_check.py`. CI uses the same checks. The sample data is deterministic, synthetic, and MIT-licensed.

## Project position

A public-repository sample scan did not find an active project with the same name and a highly isomorphic focus. Dataset Doppler deliberately focuses on explainable **version-to-version** comparison and offline static handoff rather than general data contracts, cataloging, or remote observability. See [competitor scan](docs/COMPETITOR_SCAN.md).

## Roadmap and contributing

Next: profile history directories, configurable risk thresholds, and more database adapters. Contributions are welcome; read [CONTRIBUTING.md](CONTRIBUTING.md), [security policy](SECURITY.md), and [code of conduct](CODE_OF_CONDUCT.md).

中文说明见 [README.zh-CN.md](README.zh-CN.md).
