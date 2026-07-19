# Privacy and security

Dataset Doppler reads local files or local DuckDB queries. It makes no network requests. Saved profiles contain column names, types, counts, category labels/counts, and numeric aggregate bins; they do not contain raw rows. Category labels for direct-secret column names (`password`, `secret`, `token`, `api_key`, `ssn`) are replaced with `<redacted>`. Column names and aggregate values can still be sensitive; apply your normal data-classification policy before sharing reports.
