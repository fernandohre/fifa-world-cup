"""Download and cache the openfootball World Cup 2026 dataset."""
from __future__ import annotations

import json
import os

import requests

WORLDCUP_2026_URL = (
    "https://raw.githubusercontent.com/openfootball/worldcup.json/master/"
    "2026/worldcup.json"
)


def load_raw(
    cache_path: str,
    url: str = WORLDCUP_2026_URL,
    refresh: bool = False,
) -> dict:
    """Return the parsed openfootball dataset, using a local cache when possible.

    Reads `cache_path` if it exists and `refresh` is False (no network).
    Otherwise downloads from `url`, writes it to `cache_path`, and returns it.
    On network failure with an existing cache, falls back to the cache.
    """
    if os.path.exists(cache_path) and not refresh:
        with open(cache_path, encoding="utf-8") as fh:
            return json.load(fh)

    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as exc:
        if os.path.exists(cache_path):
            print(f"WARNING: download failed ({exc}); using cached copy.")
            with open(cache_path, encoding="utf-8") as fh:
                return json.load(fh)
        raise

    os.makedirs(os.path.dirname(cache_path) or ".", exist_ok=True)
    with open(cache_path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    return data
