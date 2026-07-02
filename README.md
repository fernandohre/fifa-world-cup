# Brazil vs Norway — WC2026 Round of 16 Data Experiment

A small Python pipeline comparing Brazil's and Norway's FIFA World Cup 2026
tournament form ahead of their Round-of-16 match (2026-07-05).

## Data sources

1. **[openfootball/worldcup.json](https://github.com/openfootball/worldcup.json)**
   (public domain) — real match results and goal timelines. Used for goals,
   results, and goal timing.
2. **Unofficial FIFA API** (`api.fifa.com/api/v3`, no key) — used by `src/fifa.py`
   for **cards (discipline) and lineups/formations**, which openfootball lacks.
   Competition `17`, season `285023` (WC2026). This is an undocumented endpoint;
   it can change without notice, so requests are cached and kept low-volume. It
   does **not** expose possession or shots (that field is null / absent). If it
   is unreachable, `main.py` degrades gracefully to goals-only output.

Still **not** available for free from either source: possession, shots, shot
efficiency, xG. Those are deliberately left out rather than guessed. To add them,
swap the fetch/transform layer for a paid adapter (API-Football paid tier or
BALLDONTLIE) that emits the same `data/processed/matches.json` shape.

## Setup

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python main.py            # uses cached data if present
python main.py --refresh  # re-download source data
```

Outputs:
- `data/processed/matches.json` — per-team match records (goals/results)
- `data/processed/summary.json` — comparison summary
- `data/processed/discipline.json` — cards per team + per-match detail (FIFA)
- `data/processed/lineups.json` — formation + starting XI per match (FIFA)
- `output/goals_per_game.png`, `output/half_split.png`, `output/cumulative_gd.png`,
  `output/discipline.png`
- `output/summary.md` — 150–250 word English recap

## Test

```bash
python -m pytest -v
```

## Enum notes (FIFA adapter)

Grounded in observed WC2026 data: player `Status` 1 = starter / 2 = bench;
`Position` 0=GK, 1=DEF, 2=MID, 3=FWD; booking `Card` 1 = yellow (2/3 = red per
FIFA's standard enum; only yellows appeared in the current dataset).
