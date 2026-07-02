"""Data helpers for the Streamlit dashboard.

Loads the processed JSON and merges per-match goals (openfootball) with lineups
and cards (FIFA). The two sources disagree on some opponent spellings and even a
match date or two, so cross-source merging is done by chronological index by the
caller; these helpers merge already-aligned records.
"""
from __future__ import annotations

import json
import os


def minute_sort_key(minute_raw: str) -> tuple[int, int]:
    """Sortable key for a goal/card minute, handling stoppage time.

    "45" -> (45, 0), "45+3" -> (45, 3), "90+5'" -> (90, 5).
    """
    s = str(minute_raw).replace("'", "").strip()
    if "+" in s:
        base, extra = s.split("+", 1)
        return (int(base), int(extra or 0))
    return (int(s), 0)


def build_match_view(match: dict, lineup: dict | None, cards: dict | None) -> dict:
    """Merge one match's goals, lineup, and cards into a single view dict."""
    timeline = [
        {**g, "side": "for"} for g in match.get("goals_for_events", [])
    ] + [
        {**g, "side": "against"} for g in match.get("goals_against_events", [])
    ]
    timeline.sort(key=lambda g: minute_sort_key(g["minute"]))

    return {
        "opponent": match.get("opponent"),
        "date": match.get("date"),
        "goals_for": match.get("goals_for"),
        "goals_against": match.get("goals_against"),
        "result": match.get("result"),
        "stage": match.get("stage"),
        "goals_timeline": timeline,
        "formation": lineup.get("formation") if lineup else None,
        "starting_xi": lineup.get("starting_xi", []) if lineup else [],
        "cards": cards.get("cards", []) if cards else [],
    }


def load_processed(processed_dir: str = "data/processed") -> dict:
    """Load all processed datasets. Missing files come back as None."""

    def _read(name):
        path = os.path.join(processed_dir, name)
        if not os.path.exists(path):
            return None
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)

    return {
        "matches": _read("matches.json"),
        "summary": _read("summary.json"),
        "discipline": _read("discipline.json"),
        "lineups": _read("lineups.json"),
    }
