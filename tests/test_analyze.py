import json
from pathlib import Path

from src.analyze import summarize_team, build_comparison
from src.transform import team_matches

FIXTURE = json.loads(
    (Path(__file__).parent / "fixtures" / "sample_worldcup.json").read_text(
        encoding="utf-8"
    )
)


def test_summarize_counts_and_form():
    recs = team_matches(FIXTURE, "Brazil")  # D(1-1), W(3-0), W(2-1)
    s = summarize_team(recs)
    assert s["played"] == 3
    assert (s["wins"], s["draws"], s["losses"]) == (2, 1, 0)
    assert s["form"] == ["D", "W", "W"]
    assert s["goals_for"] == 6          # 1 + 3 + 2
    assert s["goals_against"] == 2      # 1 + 0 + 1
    assert s["goal_diff"] == 4
    assert s["gf_per_game"] == 2.0


def test_summarize_half_split():
    recs = team_matches(FIXTURE, "Brazil")
    s = summarize_team(recs)
    # scored: Morocco 32'(1), Scotland 7'(1)/45+3'(1)/60'(2), Japan 56'(2)/90+5'(2)
    assert s["first_half_scored"] == 3
    assert s["second_half_scored"] == 3
    # conceded: Morocco 21'(1), Japan 29'(1)
    assert s["first_half_conceded"] == 2
    assert s["second_half_conceded"] == 0


def test_scorers_descending():
    recs = team_matches(FIXTURE, "Brazil")
    s = summarize_team(recs)
    assert s["scorers"]["Vinícius Júnior"] == 3
    # dict is ordered highest first
    assert list(s["scorers"].values()) == sorted(
        s["scorers"].values(), reverse=True
    )


def test_build_comparison_shape():
    comp = build_comparison(FIXTURE, teams=("Brazil", "Norway"))
    assert [t["team"] for t in comp["teams"]] == ["Brazil", "Norway"]
    assert "generated" in comp
