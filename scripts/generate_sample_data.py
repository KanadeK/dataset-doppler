"""Generate deterministic, openly licensed sample dataset versions."""

from __future__ import annotations

import csv
import random
from pathlib import Path

SEED = 20260719


def _write(path: Path, fields: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def generate(destination: Path) -> None:
    randomizer = random.Random(SEED)
    v1: list[dict[str, object]] = []
    for index in range(240):
        v1.append(
            {
                "customer_id": index + 1,
                "segment": randomizer.choice(["basic", "basic", "pro"]),
                "age": 24 + randomizer.randrange(42),
                "spend": round(randomizer.gauss(80, 16), 2),
                "email_opt_in": randomizer.choice([True, False]),
            }
        )
    v2: list[dict[str, object]] = []
    for index, row in enumerate(v1):
        changed = dict(row)
        changed["customer_id"] = f"C-{row['customer_id']:04d}"  # schema type change
        changed["segment"] = "enterprise" if index % 2 else ("pro" if index % 5 else "basic")
        changed["spend"] = round(float(row["spend"]) * 1.8 + 35, 2)
        if index % 4 == 0:
            changed["age"] = ""
        changed["region"] = "APAC" if index % 3 else "EMEA"  # schema addition
        changed.pop("email_opt_in")  # schema removal
        v2.append(changed)
    v3 = [dict(row) for row in v2]
    _write(
        destination / "customer_v1.csv",
        ["customer_id", "segment", "age", "spend", "email_opt_in"],
        v1,
    )
    _write(
        destination / "customer_v2.csv", ["customer_id", "segment", "age", "spend", "region"], v2
    )
    _write(
        destination / "customer_v3.csv", ["customer_id", "segment", "age", "spend", "region"], v3
    )


if __name__ == "__main__":
    generate(Path(__file__).resolve().parents[1] / "examples" / "data")
