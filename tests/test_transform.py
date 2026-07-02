import json
from pathlib import Path

from src.transform import minute_to_half, team_matches

FIXTURE = json.loads(
    (Path(__file__).parent / "fixtures" / "sample_worldcup.json").read_text(
        encoding="utf-8"
    )
)


def test_minute_to_half_regular_and_stoppage():
    assert minute_to_half("32") == 1
    assert minute_to_half("45") == 1
    assert minute_to_half("45+3") == 1
    assert minute_to_half("46") == 2
    assert minute_to_half("90+6") == 2


def test_excludes_unplayed_match():
    recs = team_matches(FIXTURE, "Brazil")
    # fixture has 3 played Brazil matches + 1 unplayed (vs Norway)
    assert len(recs) == 3
    assert all(r["opponent"] != "Norway" for r in recs)


def test_away_match_orientation():
    recs = team_matches(FIXTURE, "Brazil")
    scotland = next(r for r in recs if r["opponent"] == "Scotland")
    assert scotland["home"] is False
    assert scotland["goals_for"] == 3      # Brazil (team2) scored 3
    assert scotland["goals_against"] == 0
    assert scotland["result"] == "W"


def test_goal_events_halves_and_orientation():
    recs = team_matches(FIXTURE, "Brazil")
    japan = next(r for r in recs if r["opponent"] == "Japan")
    # Brazil goals: 56' (2nd), 90+5' (2nd); Japan goal: 29' (1st)
    assert [g["half"] for g in japan["goals_for_events"]] == [2, 2]
    assert [g["scorer"] for g in japan["goals_for_events"]] == [
        "Casemiro", "Gabriel Martinelli"
    ]
    assert [g["half"] for g in japan["goals_against_events"]] == [1]


def test_records_sorted_by_date():
    recs = team_matches(FIXTURE, "Brazil")
    dates = [r["date"] for r in recs]
    assert dates == sorted(dates)


def test_stage_detection():
    recs = team_matches(FIXTURE, "Brazil")
    morocco = next(r for r in recs if r["opponent"] == "Morocco")
    japan = next(r for r in recs if r["opponent"] == "Japan")
    assert morocco["stage"] == "group"
    assert japan["stage"] == "knockout"
