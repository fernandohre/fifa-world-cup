"""Turn raw openfootball match data into team-oriented per-match records."""
from __future__ import annotations


def minute_to_half(minute_raw: str) -> int:
    """Return 1 or 2 for the half a goal was scored in.

    Handles stoppage-time notation: the base minute before '+' decides the half.
    "45+3" -> 1, "90+6" -> 2.
    """
    base = int(str(minute_raw).split("+", 1)[0])
    return 1 if base <= 45 else 2


def _events(goals: list[dict]) -> list[dict]:
    out = []
    for g in goals or []:
        minute = g.get("minute", "")
        out.append(
            {
                "minute": minute,
                "half": minute_to_half(minute),
                "scorer": g.get("name", ""),
            }
        )
    return out


def team_matches(raw: dict, team: str) -> list[dict]:
    """Return completed-match records for `team`, oriented to its perspective."""
    records = []
    for m in raw.get("matches", []):
        t1, t2 = m.get("team1"), m.get("team2")
        if team not in (t1, t2):
            continue
        ft = (m.get("score") or {}).get("ft")
        if not (isinstance(ft, list) and len(ft) == 2 and ft[0] is not None):
            continue  # unplayed

        home = team == t1
        gf = ft[0] if home else ft[1]
        ga = ft[1] if home else ft[0]
        for_goals = m.get("goals1") if home else m.get("goals2")
        against_goals = m.get("goals2") if home else m.get("goals1")

        if gf > ga:
            result = "W"
        elif gf < ga:
            result = "L"
        else:
            result = "D"

        records.append(
            {
                "team": team,
                "opponent": t2 if home else t1,
                "date": m.get("date", ""),
                "stage": "group" if m.get("group") else "knockout",
                "home": home,
                "goals_for": gf,
                "goals_against": ga,
                "result": result,
                "goals_for_events": _events(for_goals),
                "goals_against_events": _events(against_goals),
            }
        )

    records.sort(key=lambda r: r["date"])
    return records
