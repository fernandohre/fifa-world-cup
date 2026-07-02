"""Run the full Brazil-vs-Norway WC2026 pipeline."""
from __future__ import annotations

import argparse
import json
import os

from src.fetch import load_raw
from src.transform import team_matches
from src.analyze import build_comparison
from src.visualize import render_charts
from src.write_summary import render_summary

TEAMS = ("Brazil", "Norway")
RAW_CACHE = "data/raw/worldcup2026.json"


def main(refresh: bool = False) -> None:
    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("output", exist_ok=True)

    raw = load_raw(RAW_CACHE, refresh=refresh)

    matches = {t: team_matches(raw, t) for t in TEAMS}
    with open("data/processed/matches.json", "w", encoding="utf-8") as fh:
        json.dump(matches, fh, ensure_ascii=False, indent=2)

    comparison = build_comparison(raw, teams=TEAMS)
    with open("data/processed/summary.json", "w", encoding="utf-8") as fh:
        json.dump(comparison, fh, ensure_ascii=False, indent=2)

    charts = render_charts(raw, "output", teams=TEAMS)

    summary_md = render_summary(comparison)
    with open("output/summary.md", "w", encoding="utf-8") as fh:
        fh.write(summary_md + "\n")

    print("Wrote:")
    print("  data/processed/matches.json")
    print("  data/processed/summary.json")
    for c in charts:
        print(f"  {c}")
    print("  output/summary.md")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true",
                    help="re-download the source data instead of using cache")
    main(**vars(ap.parse_args()))
