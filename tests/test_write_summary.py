import json
from pathlib import Path

from src.analyze import build_comparison
from src.write_summary import render_summary

FIXTURE = json.loads(
    (Path(__file__).parent / "fixtures" / "sample_worldcup.json").read_text(
        encoding="utf-8"
    )
)

DISCIPLINE = {
    "Brazil": {"played": 4, "yellow": 6, "red": 0, "cards_per_game": 1.5},
    "Norway": {"played": 4, "yellow": 9, "red": 1, "cards_per_game": 2.5},
}


def test_summary_word_count_in_range():
    text = render_summary(build_comparison(FIXTURE), discipline=DISCIPLINE)
    words = len(text.split())
    assert 150 <= words <= 250, f"got {words} words"


def test_summary_mentions_both_teams():
    text = render_summary(build_comparison(FIXTURE), discipline=DISCIPLINE)
    assert "Brazil" in text and "Norway" in text


def test_summary_mentions_cards_when_discipline_present():
    text = render_summary(build_comparison(FIXTURE), discipline=DISCIPLINE)
    assert "card" in text.lower()


def test_summary_caveat_flags_possession_and_shots_not_cards():
    text = render_summary(build_comparison(FIXTURE), discipline=DISCIPLINE)
    lower = text.lower()
    assert "possession" in lower and "shots" in lower
