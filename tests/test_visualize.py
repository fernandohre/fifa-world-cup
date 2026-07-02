import json
from pathlib import Path

from src.visualize import goals_series, render_charts, render_discipline
from src.transform import team_matches

FIXTURE = json.loads(
    (Path(__file__).parent / "fixtures" / "sample_worldcup.json").read_text(
        encoding="utf-8"
    )
)


def test_goals_series_values_and_labels():
    recs = team_matches(FIXTURE, "Brazil")
    labels, gf, ga = goals_series(recs)
    assert labels == ["vs Morocco", "vs Scotland", "vs Japan"]
    assert gf == [1, 3, 2]
    assert ga == [1, 0, 1]


def test_render_charts_writes_three_pngs(tmp_path):
    paths = render_charts(FIXTURE, str(tmp_path), teams=("Brazil", "Norway"))
    assert len(paths) == 3
    for p in paths:
        assert Path(p).exists()
        assert Path(p).stat().st_size > 0


def test_render_discipline_writes_png(tmp_path):
    out = tmp_path / "discipline.png"
    disc = {
        "Brazil": {"yellow": 5, "red": 0},
        "Norway": {"yellow": 8, "red": 1},
    }
    result = render_discipline(disc, str(out))
    assert result == str(out)
    assert out.exists()
    assert out.stat().st_size > 0
