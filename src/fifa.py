"""Adapter for the unofficial FIFA API (api.fifa.com/api/v3).

Provides free WC2026 cards + lineups that openfootball lacks. No auth key.
Note: this feed does NOT expose possession or shots (BallPossession is null,
no shots field), so this adapter deliberately covers cards and lineups only.

Enum mappings are grounded in observed WC2026 data:
- Player Status: 1 = starting XI, 2 = bench.
- Position: 0=GK, 1=DEF, 2=MID, 3=FWD.
- Booking Card: 1 = yellow (observed). Reds (2, 3) follow FIFA's standard enum
  and are counted as red; only code 1 appeared in the current dataset.
"""
from __future__ import annotations

import json
import os

import requests

FIFA_COMPETITION = "17"
FIFA_SEASON = "285023"  # FIFA World Cup 2026
_BASE = "https://api.fifa.com/api/v3"
_HEADERS = {"User-Agent": "Mozilla/5.0"}

_CARD_LABELS = {1: "yellow", 2: "red", 3: "red"}
_POSITION_LABELS = {0: "GK", 1: "DEF", 2: "MID", 3: "FWD"}


def card_label(code: int) -> str:
    return _CARD_LABELS.get(code, "unknown")


def position_label(code: int) -> str:
    return _POSITION_LABELS.get(code, "unknown")


def calendar_url() -> str:
    return (
        f"{_BASE}/calendar/matches?idCompetition={FIFA_COMPETITION}"
        f"&idSeason={FIFA_SEASON}&count=110&language=en"
    )


def live_url(id_stage: str, id_match: str) -> str:
    return (
        f"{_BASE}/live/football/{FIFA_COMPETITION}/{FIFA_SEASON}/"
        f"{id_stage}/{id_match}?language=en"
    )


def _get_json(url: str, cache_path: str, refresh: bool = False) -> dict:
    """Fetch `url` as JSON with a local cache (offline-friendly, idempotent)."""
    if os.path.exists(cache_path) and not refresh:
        with open(cache_path, encoding="utf-8") as fh:
            return json.load(fh)
    try:
        resp = requests.get(url, headers=_HEADERS, timeout=30)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as exc:
        if os.path.exists(cache_path):
            print(f"WARNING: FIFA fetch failed ({exc}); using cache.")
            with open(cache_path, encoding="utf-8") as fh:
                return json.load(fh)
        raise
    os.makedirs(os.path.dirname(cache_path) or ".", exist_ok=True)
    with open(cache_path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    return data


def load_calendar(cache_path: str, refresh: bool = False) -> dict:
    return _get_json(calendar_url(), cache_path, refresh)


def load_match(
    id_stage: str, id_match: str, cache_path: str, refresh: bool = False
) -> dict:
    return _get_json(live_url(id_stage, id_match), cache_path, refresh)


def _name(name_field: list) -> str:
    if isinstance(name_field, list) and name_field:
        return name_field[0].get("Description", "")
    return ""


def find_team_matches(calendar: dict, team: str) -> list[dict]:
    """Return finished-match descriptors for `team` from a FIFA calendar."""
    out = []
    for m in calendar.get("Results", []):
        home, away = m.get("Home"), m.get("Away")
        if not home or not away:
            continue  # knockout slot with no teams yet
        hn, an = _name(home.get("TeamName")), _name(away.get("TeamName"))
        if team not in (hn, an):
            continue
        if home.get("Score") is None:
            continue  # unplayed
        out.append(
            {
                "id_stage": m.get("IdStage"),
                "id_match": m.get("IdMatch"),
                "opponent": an if team == hn else hn,
                "date": (m.get("Date") or "")[:10],
            }
        )
    return out


def team_fifa_matches(
    calendar: dict, team: str, cache_dir: str, refresh: bool = False
) -> list[dict]:
    """Fetch + parse all finished FIFA matches for `team` (cards + lineups)."""
    parsed = []
    for d in find_team_matches(calendar, team):
        cache_path = os.path.join(cache_dir, f"fifa_match_{d['id_match']}.json")
        live = load_match(d["id_stage"], d["id_match"], cache_path, refresh)
        rec = parse_team_match(live, team)
        rec["date"] = d["date"]
        parsed.append(rec)
    parsed.sort(key=lambda r: r["date"])
    return parsed


def parse_team_match(live: dict, team: str) -> dict:
    """Extract `team`'s formation, starting XI, and cards from a FIFA match."""
    home, away = live["HomeTeam"], live["AwayTeam"]
    if _name(home.get("TeamName")) == team:
        side, opp = home, away
    else:
        side, opp = away, home

    id_to_name = {
        p.get("IdPlayer"): _name(p.get("PlayerName")) for p in side.get("Players", [])
    }

    starting_xi = [
        {
            "name": _name(p.get("PlayerName")),
            "shirt": p.get("ShirtNumber"),
            "position": position_label(p.get("Position")),
        }
        for p in side.get("Players", [])
        if p.get("Status") == 1
    ]

    cards = []
    for b in side.get("Bookings", []) or []:
        code = b.get("Card")
        cards.append(
            {
                "minute": b.get("Minute"),
                "player": id_to_name.get(b.get("IdPlayer"), b.get("IdPlayer")),
                "card": card_label(code),
                "card_code": code,
            }
        )

    yellow = sum(1 for c in cards if c["card"] == "yellow")
    red = sum(1 for c in cards if c["card"] == "red")

    return {
        "team": team,
        "opponent": _name(opp.get("TeamName")),
        "formation": side.get("Tactics"),
        "starting_xi": starting_xi,
        "cards": cards,
        "yellow": yellow,
        "red": red,
    }


def discipline_summary(parsed_matches: list[dict]) -> dict:
    """Aggregate cards across a team's parsed matches."""
    played = len(parsed_matches)
    yellow = sum(m["yellow"] for m in parsed_matches)
    red = sum(m["red"] for m in parsed_matches)
    total = yellow + red
    return {
        "played": played,
        "yellow": yellow,
        "red": red,
        "cards_per_game": round(total / played, 2) if played else 0.0,
    }
