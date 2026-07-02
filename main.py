"""Run the full Brazil-vs-Norway WC2026 pipeline."""
from __future__ import annotations

import argparse
import json
import os

from src.fetch import load_raw
from src.transform import team_matches
from src.analyze import build_comparison
from src.visualize import render_charts, render_discipline
from src.write_summary import render_summary
from src import fifa

TEAMS = ("Brazil", "Norway")
RAW_CACHE = "data/raw/worldcup2026.json"
FIFA_CALENDAR_CACHE = "data/raw/fifa_calendar.json"
FIFA_MATCH_CACHE_DIR = "data/raw"


def _collect_fifa(refresh: bool):
    """Fetch cards + lineups from the unofficial FIFA API.

    Returns (discipline_by_team, lineups, discipline_detail) or None on failure
    (the pipeline continues with openfootball-only output).
    """
    try:
        calendar = fifa.load_calendar(FIFA_CALENDAR_CACHE, refresh=refresh)
        discipline_by_team, lineups, detail = {}, {}, {}
        for team in TEAMS:
            parsed = fifa.team_fifa_matches(
                calendar, team, FIFA_MATCH_CACHE_DIR, refresh=refresh
            )
            discipline_by_team[team] = fifa.discipline_summary(parsed)
            detail[team] = [
                {"opponent": m["opponent"], "date": m["date"],
                 "yellow": m["yellow"], "red": m["red"], "cards": m["cards"]}
                for m in parsed
            ]
            lineups[team] = [
                {"opponent": m["opponent"], "date": m["date"],
                 "formation": m["formation"], "starting_xi": m["starting_xi"]}
                for m in parsed
            ]
        return discipline_by_team, lineups, detail
    except Exception as exc:  # unofficial API; degrade gracefully
        print(f"WARNING: FIFA data unavailable ({exc}); "
              "producing goals-only output.")
        return None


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

    written = [
        "data/processed/matches.json",
        "data/processed/summary.json",
        *charts,
    ]

    fifa_data = _collect_fifa(refresh)
    discipline = None
    if fifa_data is not None:
        discipline, lineups, detail = fifa_data
        with open("data/processed/discipline.json", "w", encoding="utf-8") as fh:
            json.dump({"summary": discipline, "detail": detail}, fh,
                      ensure_ascii=False, indent=2)
        with open("data/processed/lineups.json", "w", encoding="utf-8") as fh:
            json.dump(lineups, fh, ensure_ascii=False, indent=2)
        disc_chart = render_discipline(discipline, "output/discipline.png")
        written += [
            "data/processed/discipline.json",
            "data/processed/lineups.json",
            disc_chart,
        ]

    summary_md = render_summary(comparison, discipline=discipline)
    with open("output/summary.md", "w", encoding="utf-8") as fh:
        fh.write(summary_md + "\n")
    written.append("output/summary.md")

    print("Wrote:")
    for w in written:
        print(f"  {w}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true",
                    help="re-download the source data instead of using cache")
    main(**vars(ap.parse_args()))
