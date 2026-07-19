"""Command-line interface for offline profiling and reporting."""

from __future__ import annotations

import argparse
from pathlib import Path

from dataset_doppler.adapters.files import load_profile, save_profile
from dataset_doppler.adapters.reports import export_html, export_json
from dataset_doppler.domain.drift import compare_profiles
from dataset_doppler.services.analyze import profile_dataset


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dataset-doppler", description="Profile dataset versions and explain drift."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    profile = commands.add_parser("profile", help="Profile one CSV or Parquet file.")
    profile.add_argument("dataset", type=Path)
    profile.add_argument("--version", required=True)
    profile.add_argument("--output", type=Path, required=True)
    compare = commands.add_parser("compare", help="Compare two saved profiles and export reports.")
    compare.add_argument("baseline", type=Path)
    compare.add_argument("candidate", type=Path)
    compare.add_argument("--json", type=Path, required=True)
    compare.add_argument("--html", type=Path, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "profile":
        profile = profile_dataset(args.dataset, args.version)
        print(save_profile(profile, args.output))
        return 0
    report = compare_profiles(load_profile(args.baseline), load_profile(args.candidate))
    print(export_json(report, args.json))
    print(export_html(report, args.html))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
