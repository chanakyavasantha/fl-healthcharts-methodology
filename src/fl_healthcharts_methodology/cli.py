"""Command-line interface for the methodology workbook builder."""

from __future__ import annotations

import argparse
from pathlib import Path

from .config import get_default_profile_year
from .workbook import build_from_public_profiles


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a county indicator workbook from FL Health CHARTS public profiles.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    build = subparsers.add_parser("build", help="Fetch public profiles and build the workbook.")
    build.add_argument("--output", default="outputs/initiative_indicator_county_rates.xlsx", type=Path)
    build.add_argument("--raw-dir", default="data/raw", type=Path)
    build.add_argument(
        "--year",
        default=get_default_profile_year(),
        type=int,
        help="FL Health CHARTS profile year. Defaults to FL_HEALTHCHARTS_PROFILE_YEAR or 2024.",
    )

    args = parser.parse_args()
    if args.command == "build":
        path = build_from_public_profiles(args.output, args.raw_dir, year=args.year)
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
