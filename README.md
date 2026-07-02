# Brazil vs Norway — WC2026 Round of 16 Data Experiment

A small Python pipeline that compares Brazil's and Norway's FIFA World Cup 2026
tournament form ahead of their Round-of-16 match (2026-07-05). It pulls real
match data, structures it, produces comparison charts, and writes a short
data-driven English recap.

## Architecture

Following the [C4 model](https://c4model.com/), rendered as Mermaid so it shows
directly on GitHub.

### Level 1 — System context

Who uses the system and which external data sources it depends on.

```mermaid
flowchart LR
    user(["You<br/>(analyst / content creator)"])

    subgraph system["WC2026 Analysis System"]
        pipeline["Data pipeline<br/>main.py"]
        dashboard["Interactive dashboard<br/>dashboard.py (Streamlit)"]
    end

    of[("openfootball<br/>public-domain JSON")]
    fifa[("Unofficial FIFA API<br/>api.fifa.com/api/v3")]

    user -->|python main.py| pipeline
    user -->|streamlit run + explores| dashboard
    pipeline -->|HTTP GET goals and results| of
    pipeline -->|HTTP GET cards and lineups| fifa
    pipeline -->|writes JSON, PNG, MD| dashboard
```

### Level 2/3 — Components & data flow

How the modules interact. Cylinders are on-disk stores; the pipeline is
orchestrated end-to-end by `main.py`.

```mermaid
flowchart TB
    user(["You"])

    subgraph ext["External sources"]
        of[("openfootball JSON")]
        fifaapi[("FIFA API v3")]
    end

    subgraph raw["data/raw (cache)"]
        rawof[("worldcup2026.json")]
        rawfifa[("fifa_*.json")]
    end

    subgraph pipe["Pipeline · main.py"]
        fetch["fetch.py"]
        fifamod["fifa.py"]
        transform["transform.py"]
        analyze["analyze.py"]
        visualize["visualize.py"]
        summary["write_summary.py"]
    end

    subgraph proc["data/processed"]
        matches[("matches.json")]
        summ[("summary.json")]
        disc[("discipline.json")]
        lineups[("lineups.json")]
    end

    subgraph out["output"]
        png[("charts *.png")]
        md[("summary.md")]
    end

    subgraph dash["Dashboard · dashboard.py"]
        dd["dashboard_data.py<br/>join helpers"]
        i18n["i18n.py<br/>EN-US / PT-BR"]
    end

    user -->|python main.py| fetch
    user -->|streamlit run| dash

    of --> fetch --> rawof --> transform
    fifaapi --> fifamod --> rawfifa --> fifamod
    transform --> matches
    matches --> analyze --> summ
    fifamod --> disc
    fifamod --> lineups

    matches --> visualize
    summ --> visualize --> png
    disc --> visualize
    summ --> summary
    disc --> summary --> md

    matches --> dd
    summ --> dd
    disc --> dd
    lineups --> dd
    dd --> dash
    i18n --> dash
```

**Reading it:** openfootball supplies goals/results (`fetch.py` → `transform.py`
→ `analyze.py`); the unofficial FIFA API supplies cards + lineups (`fifa.py`).
Both land in `data/processed/`, which `visualize.py` and `write_summary.py` turn
into charts and a recap, and which the Streamlit dashboard reads live via
`dashboard_data.py` (with `i18n.py` localizing every label).

## Requirements

- **Python 3.10+**
- Internet access on first run (data is cached afterwards)

## Run it locally

```bash
# 1. Clone / open the project
cd fifa-world-cup

# 2. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
# (equivalent to: pip install requests pandas matplotlib pytest)

# 4. Run the pipeline
python main.py                   # uses cached data if present
python main.py --refresh         # force re-download of source data
```

That's it. Outputs are written to `data/processed/` and `output/`.

## Interactive dashboard

After running `python main.py` at least once (to generate the data), launch the
local dashboard:

```bash
source .venv/bin/activate
streamlit run dashboard.py
```

It opens in your browser (http://localhost:8501). Use the **Language** selector
in the sidebar to switch between **English (EN-US)** and **Português (PT-BR)** —
all labels, tables, tabs, team names, result codes (W/D/L ↔ V/E/D), and position
codes (GK/DEF/… ↔ GOL/ZAG/…) are translated.

Tabs:
- **At a glance** — form, goals, and cards/game for both teams
- **Overview** — goals per game + form trajectory, with sortable match tables
- **Goal timing** — first- vs second-half split
- **Discipline** — cards by type and a per-match booking log
- **Match explorer** — pick any match to see its goal timeline, starting XI +
  formation, and cards
- **Raw data** — browse the underlying JSON

If the data hasn't been generated yet, the dashboard shows a **Generate data**
button that runs the pipeline for you.

## Outputs

| File | Contents |
|------|----------|
| `data/processed/matches.json` | Per-team match records (goals, results, timeline) |
| `data/processed/summary.json` | Comparison summary (form, goals for/against, timing) |
| `data/processed/discipline.json` | Cards per team + per-match detail (FIFA) |
| `data/processed/lineups.json` | Formation + starting XI per match (FIFA) |
| `output/goals_per_game.png` | Goals for vs against, per game |
| `output/half_split.png` | First- vs second-half goal timing |
| `output/cumulative_gd.png` | Form trajectory (cumulative goal difference) |
| `output/discipline.png` | Yellow/red cards by team |
| `output/summary.md` | 150–250 word English recap |

## Run the tests

```bash
source .venv/bin/activate
pip install -r requirements.txt   # if not already installed
python -m pytest -v
```

## Data sources

1. **[openfootball/worldcup.json](https://github.com/openfootball/worldcup.json)**
   (public domain, no key) — real match results and goal timelines. Used for
   goals, results, and goal timing.
2. **Unofficial FIFA API** (`api.fifa.com/api/v3`, no key) — used by `src/fifa.py`
   for **cards (discipline) and lineups/formations**, which openfootball lacks
   (competition `17`, season `285023` = WC2026). Undocumented endpoint, so
   requests are cached and kept low-volume. If it is unreachable, `main.py`
   degrades gracefully to goals-only output.

**Not available for free** from either source: possession, shots, shot
efficiency, xG. These are deliberately left out (never fabricated). To add them,
swap the fetch/transform layer for a paid adapter (API-Football paid tier or
BALLDONTLIE) that emits the same `data/processed/matches.json` shape.

## Project layout

```
main.py                 Pipeline entry point (fetch → transform → analyze → visualize → recap)
dashboard.py            Streamlit interactive dashboard
src/fetch.py            Download + cache the openfootball dataset
src/transform.py        Team-oriented per-match records + goal-timing
src/analyze.py          Comparison summary (form, goals, timing)
src/fifa.py             Unofficial FIFA API adapter (cards + lineups)
src/visualize.py        Charts (matplotlib)
src/write_summary.py    Templated English recap
src/dashboard_data.py   Data-join helpers for the dashboard
src/i18n.py             EN-US / PT-BR translations for the dashboard
tests/                  pytest suite (39 tests)
```

## Notes

- Data is cached under `data/raw/` (git-ignored) so reruns don't re-hit the network.
  Use `--refresh` to update.
- FIFA enum mappings are grounded in observed WC2026 data: player `Status`
  1=starter / 2=bench; `Position` 0=GK, 1=DEF, 2=MID, 3=FWD; booking `Card`
  1=yellow (2/3=red per FIFA's standard enum; only yellows appeared this tournament).
