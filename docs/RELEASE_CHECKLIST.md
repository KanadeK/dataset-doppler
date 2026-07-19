# Release checklist

- [ ] Working tree clean; version matches `pyproject.toml` and changelog.
- [ ] `make verify`, `make demo`, and `make package` pass.
- [ ] `dist-release/` has wheel, sdist, report, sample ZIP, and SHA256SUMS.
- [ ] Secret scan and empty-shell marker scan pass.
- [ ] Git author/committer match authenticated GitHub user.
- [ ] CI is green before tag and Release creation.
