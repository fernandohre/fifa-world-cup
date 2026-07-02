import json
from pathlib import Path

from src.analyze import build_comparison
from src.write_summary import render_summary

FIXTURE = json.loads(
    (Path(__file__).parent / "fixtures" / "sample_worldcup.json").read_text(
        encoding="utf-8"
    )
)


def test_summary_word_count_in_range():
    text = render_summary(build_comparison(FIXTURE))
    words = len(text.split())
    assert 150 <= words <= 250, f"got {words} words"


def test_summary_mentions_both_teams_and_data_caveat():
    text = render_summary(build_comparison(FIXTURE))
    assert "Brazil" in text and "Norway" in text
    assert "possession" in text.lower()  # the unavailable-data flag
