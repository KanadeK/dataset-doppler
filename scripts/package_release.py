"""Build release artifacts, generate a real demo, and checksum every output."""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    built = subprocess.run([sys.executable, "-m", "build"], cwd=root, check=False)
    if built.returncode:
        return built.returncode
    demo = subprocess.run([sys.executable, "scripts/demo.py"], cwd=root, check=False)
    if demo.returncode:
        return demo.returncode
    destination = root / "dist-release"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir()
    for artifact in (root / "dist").iterdir():
        shutil.copy2(artifact, destination / artifact.name)
    for artifact in (root / "reports").glob("customer_v1_to_v2.*"):
        shutil.copy2(artifact, destination / artifact.name)
    sample_zip = destination / "dataset-doppler-0.1.0-sample-data.zip"
    with zipfile.ZipFile(sample_zip, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for sample in sorted((root / "examples" / "data").glob("*.csv")):
            archive.write(sample, sample.relative_to(root))
    artifacts = sorted(item for item in destination.iterdir() if item.name != "SHA256SUMS.txt")
    (destination / "SHA256SUMS.txt").write_text(
        "".join(f"{_sha256(item)}  {item.name}\n" for item in artifacts), encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
