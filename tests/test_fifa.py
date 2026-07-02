import json
from pathlib import Path

from src.fifa import (
    card_label,
    position_label,
    parse_team_match,
    discipline_summary,
    find_team_matches,
)

CALENDAR = {
    "Results": [
        {
            "IdStage": "289273", "IdMatch": "400021456", "Date": "2026-06-13T19:00:00Z",
            "Home": {"Score": 1, "TeamName": [{"Description": "Brazil"}]},
            "Away": {"Score": 1, "TeamName": [{"Description": "Morocco"}]},
        },
        {
            "IdStage": "289288", "IdMatch": "400021532", "Date": "2026-07-05T19:00:00Z",
            "Home": {"Score": None, "TeamName": [{"Description": "Brazil"}]},
            "Away": {"Score": None, "TeamName": [{"Description": "Norway"}]},
        },
        {
            "IdStage": "289288", "IdMatch": "400099999", "Date": "2026-07-06T19:00:00Z",
            "Home": None,
            "Away": None,
        },
    ]
}

FIFA_MATCH = json.loads(
    (Path(__file__).parent / "fixtures" / "sample_fifa_match.json").read_text(
        encoding="utf-8"
    )
)


def test_card_label_maps_codes():
    assert card_label(1) == "yellow"
    assert card_label(2) == "red"
    assert card_label(3) == "red"
    assert card_label(99) == "unknown"


def test_position_label_maps_codes():
    assert position_label(0) == "GK"
    assert position_label(1) == "DEF"
    assert position_label(2) == "MID"
    assert position_label(3) == "FWD"
    assert position_label(99) == "unknown"


def test_parse_team_match_home_orientation_and_formation():
    r = parse_team_match(FIFA_MATCH, "Brazil")
    assert r["team"] == "Brazil"
    assert r["opponent"] == "Morocco"
    assert r["formation"] == "4-4-2"


def test_parse_team_match_starting_xi_excludes_bench():
    r = parse_team_match(FIFA_MATCH, "Brazil")
    names = [p["name"] for p in r["starting_xi"]]
    assert "EDERSON" not in names           # Status 2 = bench
    assert names == ["ALISSON", "MARQUINHOS", "CASEMIRO", "VINICIUS JUNIOR"]
    gk = r["starting_xi"][0]
    assert gk["position"] == "GK"
    assert gk["shirt"] == 1


def test_parse_team_match_cards_join_player_name():
    r = parse_team_match(FIFA_MATCH, "Brazil")
    assert r["yellow"] == 1
    assert r["red"] == 0
    assert r["cards"] == [
        {"minute": "37'", "player": "CASEMIRO", "card": "yellow", "card_code": 1}
    ]


def test_parse_team_match_counts_red_from_away_side():
    r = parse_team_match(FIFA_MATCH, "Morocco")
    # Morocco has a yellow (code 1) and a red (code 2)
    assert r["yellow"] == 1
    assert r["red"] == 1


def test_find_team_matches_returns_finished_only():
    found = find_team_matches(CALENDAR, "Brazil")
    assert len(found) == 1  # excludes the unplayed R16 and the TBD/None match
    m = found[0]
    assert m["id_stage"] == "289273"
    assert m["id_match"] == "400021456"
    assert m["opponent"] == "Morocco"
    assert m["date"] == "2026-06-13"


def test_discipline_summary_aggregates_per_team():
    braz = parse_team_match(FIFA_MATCH, "Brazil")
    # simulate two matches for Brazil
    summary = discipline_summary([braz, braz])
    assert summary["played"] == 2
    assert summary["yellow"] == 2
    assert summary["red"] == 0
    assert summary["cards_per_game"] == 1.0
