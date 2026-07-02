"""Render a short, data-driven English recap from the comparison summary."""
from __future__ import annotations


def _form(s: dict) -> str:
    return "-".join(s["form"])


def _tendency(first: int, second: int) -> str:
    if second > first:
        return "later in games"
    if first > second:
        return "early in games"
    return "evenly across both halves"


def _discipline_sentence(a_name: str, b_name: str, discipline: dict) -> str:
    da = discipline.get(a_name, {})
    db = discipline.get(b_name, {})
    return (
        f"On discipline, {a_name} have taken {da.get('yellow', 0)} yellow and "
        f"{da.get('red', 0)} red cards ({da.get('cards_per_game', 0)} per game) "
        f"to {b_name}'s {db.get('yellow', 0)} yellow and {db.get('red', 0)} red "
        f"({db.get('cards_per_game', 0)} per game). "
    )


def render_summary(comparison: dict, discipline: dict | None = None) -> str:
    a, b = comparison["teams"]
    a_tend = _tendency(a["first_half_scored"], a["second_half_scored"])
    b_tend = _tendency(b["first_half_scored"], b["second_half_scored"])

    if discipline:
        discipline_line = _discipline_sentence(a["team"], b["team"], discipline)
        caveat = (
            "Note: this free dataset covers goals, results, cards and lineups "
            "— possession and shots were not available, so shot efficiency is "
            "outside this read."
        )
    else:
        discipline_line = ""
        caveat = (
            "Note: this free dataset covers goals and results only — "
            "possession, shots, and cards were not available, so shot "
            "efficiency and discipline are outside this read."
        )

    return (
        f"## Brazil vs Norway — Round of 16 form check\n\n"
        f"Ahead of the July 5 Round-of-16 tie, the tournament data frames a "
        f"contrast in style. {a['team']} arrive on a "
        f"{a['wins']}W-{a['draws']}D-{a['losses']}L run "
        f"(form {_form(a)}), scoring {a['goals_for']} goals and conceding "
        f"{a['goals_against']} across {a['played']} matches — "
        f"{a['gf_per_game']} for and {a['ga_per_game']} against per game. "
        f"{b['team']} come in at {b['wins']}W-{b['draws']}D-{b['losses']}L "
        f"(form {_form(b)}), with {b['goals_for']} scored and "
        f"{b['goals_against']} conceded — {b['gf_per_game']} for and "
        f"{b['ga_per_game']} against per game. The defensive gap is the "
        f"clearest signal: {a['team']}'s {a['goals_against']} goals allowed "
        f"versus {b['team']}'s {b['goals_against']}. "
        f"On timing, {a['team']} have tended to score {a_tend} "
        f"({a['first_half_scored']} first-half, {a['second_half_scored']} "
        f"second-half goals), while {b['team']} score {b_tend} "
        f"({b['first_half_scored']} vs {b['second_half_scored']}). "
        f"{discipline_line}"
        f"{b['team']}'s higher output but leakier defence suggests an "
        f"open game if they push; {a['team']}'s tighter back line is the "
        f"edge on paper. {caveat}"
    )
