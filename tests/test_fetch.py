import json

from src.fetch import load_raw, WORLDCUP_2026_URL


def test_load_raw_reads_cache_without_network(tmp_path):
    cache = tmp_path / "wc.json"
    payload = {"name": "World Cup 2026", "matches": [{"date": "2026-06-13"}]}
    cache.write_text(json.dumps(payload), encoding="utf-8")

    # url points at an unreachable host; must NOT be contacted because cache exists
    result = load_raw(str(cache), url="http://127.0.0.1:0/nope", refresh=False)

    assert result == payload


def test_url_constant_targets_2026_openfootball():
    assert "openfootball" in WORLDCUP_2026_URL
    assert "2026" in WORLDCUP_2026_URL
