"""Enforce release prerequisites; returns nonzero on the first failed gate."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path


def _run(command: list[str], root: Path) -> int:
    return subprocess.run(command, cwd=root, check=False).returncode


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    status = subprocess.run(
        ["git", "status", "--porcelain"], cwd=root, capture_output=True, check=False, text=True
    )
    if status.returncode or status.stdout.strip():
        print("working tree must be clean before release", file=sys.stderr)
        return 1
    expected_author = subprocess.run(
        ["git", "config", "user.name"], cwd=root, capture_output=True, check=False, text=True
    )
    authors = subprocess.run(
        ["git", "log", "--format=%an"], cwd=root, capture_output=True, check=False, text=True
    )
    if (
        expected_author.returncode
        or authors.returncode
        or set(authors.stdout.splitlines()) != {expected_author.stdout.strip()}
    ):
        print("commit authors do not match the configured identity", file=sys.stderr)
        return 1
    version = re.search(
        r'^version = "([^"]+)"', (root / "pyproject.toml").read_text(encoding="utf-8"), re.MULTILINE
    )
    if not version or f"v{version.group(1)}" not in (root / "CHANGELOG.md").read_text(
        encoding="utf-8"
    ):
        print("version and changelog are inconsistent", file=sys.stderr)
        return 1
    if not (root / "dist-release" / "SHA256SUMS.txt").exists():
        print("release artifacts are missing; run package first", file=sys.stderr)
        return 1
    forbidden = re.compile(
        r"(?:BEGIN [A-Z ]*PRIVATE KEY|gh[opusr]_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16})"
    )
    for file_path in root.rglob("*"):
        if (
            file_path.is_file()
            and ".git" not in file_path.parts
            and file_path.stat().st_size < 2_000_000
        ):
            if forbidden.search(file_path.read_text(encoding="utf-8", errors="ignore")):
                print(f"possible secret in {file_path.relative_to(root)}", file=sys.stderr)
                return 1
    marker_pattern = "|".join(
        [
            "TO" + "DO",
            "FIX" + "ME",
            "Not" + "Implemented",
            "place" + "holder",
            "coming" + " soon",
            "lorem" + " ipsum",
        ]
    )
    markers = subprocess.run(
        ["git", "grep", "-nE", marker_pattern, "--", ":!docs/ROADMAP.md"],
        cwd=root,
        check=False,
    )
    if markers.returncode not in (0, 1):
        return markers.returncode
    if markers.returncode == 0:
        print("empty-shell marker found", file=sys.stderr)
        return 1
    if _run([sys.executable, "scripts/verify.py"], root):
        return 1
    if _run(["git", "diff", "--check"], root):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
