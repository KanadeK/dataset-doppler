# Architecture

`domain/` contains serializable profiles and pure drift mathematics. `adapters/` translates CSV/Parquet, DuckDB, and report files. `services/` orchestrates profile and comparison use cases. `cli.py` and `ui/app.py` are thin real-user interfaces over those services.

Profiles keep schema and aggregates only. Numeric histograms are rebucketed over a common range to estimate PSI; categorical counts use Jensen–Shannon divergence. This makes reports portable and offline while avoiding raw-row persistence.
