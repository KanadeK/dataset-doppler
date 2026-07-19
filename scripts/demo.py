"""Run the committed sample through profile, comparison and static export."""

from __future__ import annotations

from pathlib import Path

from dataset_doppler.adapters.files import save_profile
from dataset_doppler.adapters.reports import export_html, export_json
from dataset_doppler.domain.drift import compare_profiles
from dataset_doppler.services.analyze import profile_dataset


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    data, output = root / "examples" / "data", root / "reports"
    before = profile_dataset(data / "customer_v1.csv", "customer-v1")
    after = profile_dataset(data / "customer_v2.csv", "customer-v2")
    save_profile(before, output / "customer_v1.profile.json")
    save_profile(after, output / "customer_v2.profile.json")
    report = compare_profiles(before, after)
    export_json(report, output / "customer_v1_to_v2.json")
    export_html(report, output / "customer_v1_to_v2.html")
    print(output / "customer_v1_to_v2.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
