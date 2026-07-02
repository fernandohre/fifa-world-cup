"""Compute a comparison summary from team-oriented match records."""
from __future__ import annotations

from collections import Counter
from datetime import date

from src.transform import team_matches


def summarize_team(records: list[dict], team: str | None = None) -> dict:
    played = len(records)
    wins = sum(1 for r in records if r["result"] == "W")
    draws = sum(1 for r in records if r["result"] == "D")
    losses = sum(1 for r in records if r["result"] == "L")
    gf = sum(r["goals_for"] for r in records)
    ga = sum(r["goals_against"] for r in records)

    fh_scored = sum(
        1 for r in records for g in r["goals_for_events"] if g["half"] == 1
    )
    sh_scored = sum(
        1 for r in records for g in r["goals_for_events"] if g["half"] == 2
    )
    fh_conceded = sum(
        1 for r in records for g in r["goals_against_events"] if g["half"] == 1
    )
    sh_conceded = sum(
        1 for r in records for g in r["goals_against_events"] if g["half"] == 2
    )

    scorer_counts = Counter(
        g["scorer"] for r in records for g in r["goals_for_events"] if g["scorer"]
    )
    scorers = dict(scorer_counts.most_common())

    return {
        "team": team or (records[0]["team"] if records else ""),
        "played": played,
        "wins": wins,
        "draws": draws,
        "losses": losses,
        "form": [r["result"] for r in records],
        "goals_for": gf,
        "goals_against": ga,
        "goal_diff": gf - ga,
        "gf_per_game": round(gf / played, 2) if played else 0.0,
        "ga_per_game": round(ga / played, 2) if played else 0.0,
        "first_half_scored": fh_scored,
        "second_half_scored": sh_scored,
        "first_half_conceded": fh_conceded,
        "second_half_conceded": sh_conceded,
        "scorers": scorers,
    }


def build_comparison(
    raw: dict, teams: tuple[str, str] = ("Brazil", "Norway")
) -> dict:
    return {
        "teams": [summarize_team(team_matches(raw, t), team=t) for t in teams],
        "generated": date.today().isoformat(),
    }
