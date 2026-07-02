from src.dashboard_data import minute_sort_key, build_match_view

MATCH = {
    "opponent": "Morocco",
    "date": "2026-06-13",
    "goals_for": 1,
    "goals_against": 1,
    "result": "D",
    "goals_for_events": [{"minute": "32", "half": 1, "scorer": "Vinícius Júnior"}],
    "goals_against_events": [{"minute": "21", "half": 1, "scorer": "Ismael Saibari"}],
}
LINEUP = {
    "opponent": "Morocco",
    "date": "2026-06-13",
    "formation": "4-4-2",
    "starting_xi": [{"name": "ALISSON", "shirt": 1, "position": "GK"}],
}
CARDS = {
    "opponent": "Morocco",
    "date": "2026-06-13",
    "yellow": 1,
    "red": 0,
    "cards": [{"minute": "37'", "player": "CASEMIRO", "card": "yellow", "card_code": 1}],
}


def test_minute_sort_key_orders_stoppage_time():
    assert minute_sort_key("45") < minute_sort_key("45+3")
    assert minute_sort_key("45+3") < minute_sort_key("46")
    assert minute_sort_key("9") < minute_sort_key("10")
    assert minute_sort_key("90+5'") > minute_sort_key("90")


def test_build_match_view_merges_and_sorts_timeline():
    view = build_match_view(MATCH, LINEUP, CARDS)
    assert view["opponent"] == "Morocco"
    assert view["result"] == "D"
    # timeline combines for/against and sorts by minute (21' before 32')
    tl = view["goals_timeline"]
    assert [g["minute"] for g in tl] == ["21", "32"]
    assert [g["side"] for g in tl] == ["against", "for"]
    assert view["formation"] == "4-4-2"
    assert view["starting_xi"][0]["name"] == "ALISSON"
    assert view["cards"][0]["player"] == "CASEMIRO"


def test_build_match_view_without_fifa_data():
    view = build_match_view(MATCH, None, None)
    assert view["formation"] is None
    assert view["starting_xi"] == []
    assert view["cards"] == []
    # goals timeline still works from openfootball data
    assert len(view["goals_timeline"]) == 2
