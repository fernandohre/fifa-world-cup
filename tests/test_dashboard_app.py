"""Smoke test: the Streamlit app runs end-to-end without raising.

Requires data/processed/ to be populated (run `python main.py` first).
"""
from pathlib import Path

import pytest

from streamlit.testing.v1 import AppTest

PROCESSED = Path(__file__).parent.parent / "data" / "processed" / "matches.json"


@pytest.mark.skipif(
    not PROCESSED.exists(),
    reason="processed data not generated yet (run `python main.py`)",
)
def test_dashboard_runs_without_exception():
    at = AppTest.from_file("dashboard.py", default_timeout=60).run()
    assert not at.exception, at.exception
    assert at.title[0].value.startswith("🇧🇷")
    # all five tabs present
    assert len(at.tabs) == 5
