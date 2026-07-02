"""Interactive local dashboard for the Brazil vs Norway WC2026 experiment.

Run with:  streamlit run dashboard.py

Reads the processed JSON in data/processed/. If it's missing, use the button in
the app (or run `python main.py` first) to generate it.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src.dashboard_data import load_processed, build_match_view

TEAMS = ("Brazil", "Norway")
TEAM_COLORS = {"Brazil": "#2f9e41", "Norway": "#c8102e"}

st.set_page_config(page_title="Brazil vs Norway — WC2026", layout="wide")


@st.cache_data
def _load():
    return load_processed()


def _generate_data():
    import main
    main.main()


data = _load()

st.title("🇧🇷 Brazil vs 🇳🇴 Norway — WC2026 Round of 16")
st.caption("Tournament form heading into the July 5 knockout tie. "
           "Goals/results from openfootball; cards + lineups from the FIFA API.")

if not data["matches"]:
    st.warning("No processed data found. Generate it now (downloads + caches).")
    if st.button("Generate data"):
        with st.spinner("Running the pipeline…"):
            _generate_data()
        st.cache_data.clear()
        st.rerun()
    st.stop()

matches = data["matches"]
summary = data["summary"]
discipline = data["discipline"]
lineups = data["lineups"]
has_fifa = discipline is not None and lineups is not None

# ---- KPI row -------------------------------------------------------------
st.subheader("At a glance")
cols = st.columns(2)
by_team = {t["team"]: t for t in (summary["teams"] if summary else [])}
for col, team in zip(cols, TEAMS):
    s = by_team.get(team, {})
    with col:
        st.markdown(f"### {team}")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Form", "".join(s.get("form", [])))
        c2.metric("Goals for", s.get("goals_for"))
        c3.metric("Goals against", s.get("goals_against"))
        cpg = (discipline["summary"][team]["cards_per_game"]
               if has_fifa else "—")
        c4.metric("Cards / game", cpg)

# ---- Tabs ----------------------------------------------------------------
tab_overview, tab_timing, tab_disc, tab_match, tab_raw = st.tabs(
    ["Overview", "Goal timing", "Discipline", "Match explorer", "Raw data"]
)

with tab_overview:
    st.markdown("#### Goals for vs against, per game")
    ocols = st.columns(2)
    for col, team in zip(ocols, TEAMS):
        recs = matches[team]
        df = pd.DataFrame({
            "For": [r["goals_for"] for r in recs],
            "Against": [r["goals_against"] for r in recs],
        }, index=[f"vs {r['opponent']}" for r in recs])
        with col:
            st.markdown(f"**{team}**")
            st.bar_chart(df, color=["#2f9e41", "#bbbbbb"])
            st.dataframe(
                pd.DataFrame([
                    {"Opponent": r["opponent"], "Date": r["date"],
                     "Result": r["result"],
                     "Score": f"{r['goals_for']}-{r['goals_against']}",
                     "Stage": r["stage"]}
                    for r in recs
                ]),
                hide_index=True, use_container_width=True,
            )

    st.markdown("#### Form trajectory (cumulative goal difference)")
    gd = {}
    for team in TEAMS:
        run, series = 0, []
        for r in matches[team]:
            run += r["goals_for"] - r["goals_against"]
            series.append(run)
        gd[team] = series
    st.line_chart(pd.DataFrame(gd), color=[TEAM_COLORS["Brazil"],
                                           TEAM_COLORS["Norway"]])

with tab_timing:
    st.markdown("#### First-half vs second-half goals")
    rows = ["first_half_scored", "second_half_scored",
            "first_half_conceded", "second_half_conceded"]
    labels = ["1H scored", "2H scored", "1H conceded", "2H conceded"]
    df = pd.DataFrame(
        {t["team"]: [t[k] for k in rows] for t in summary["teams"]},
        index=labels,
    )
    st.bar_chart(df, color=[TEAM_COLORS["Brazil"], TEAM_COLORS["Norway"]])
    st.dataframe(df, use_container_width=True)

with tab_disc:
    if not has_fifa:
        st.info("FIFA cards data unavailable — run the pipeline with network "
                "access to populate discipline.")
    else:
        st.markdown("#### Cards by type (tournament total)")
        df = pd.DataFrame(
            {team: [discipline["summary"][team]["yellow"],
                    discipline["summary"][team]["red"]] for team in TEAMS},
            index=["Yellow", "Red"],
        )
        st.bar_chart(df, color=[TEAM_COLORS["Brazil"], TEAM_COLORS["Norway"]])
        st.markdown("#### Cards per match")
        detail_rows = []
        for team in TEAMS:
            for m in discipline["detail"][team]:
                detail_rows.append({
                    "Team": team, "Opponent": m["opponent"], "Date": m["date"],
                    "Yellow": m["yellow"], "Red": m["red"],
                    "Bookings": ", ".join(
                        f"{c['player']} {c['minute']} ({c['card']})"
                        for c in m["cards"]) or "—",
                })
        st.dataframe(pd.DataFrame(detail_rows), hide_index=True,
                     use_container_width=True)

with tab_match:
    st.markdown("#### Drill into a single match")
    team = st.selectbox("Team", TEAMS)
    recs = matches[team]
    idx = st.selectbox(
        "Match", range(len(recs)),
        format_func=lambda i: (f"{recs[i]['date']} vs {recs[i]['opponent']} "
                               f"({recs[i]['goals_for']}-{recs[i]['goals_against']})"),
    )
    lineup = lineups[team][idx] if has_fifa else None
    cards = discipline["detail"][team][idx] if has_fifa else None
    view = build_match_view(recs[idx], lineup, cards)

    left, right = st.columns([1, 1])
    with left:
        st.metric(f"Result vs {view['opponent']}",
                  f"{view['goals_for']}-{view['goals_against']} "
                  f"({view['result']})")
        st.markdown("**Goal timeline**")
        if view["goals_timeline"]:
            st.dataframe(pd.DataFrame([
                {"Minute": g["minute"], "Half": g["half"],
                 "Scorer": g["scorer"],
                 "Side": "⚽ for" if g["side"] == "for" else "conceded"}
                for g in view["goals_timeline"]
            ]), hide_index=True, use_container_width=True)
        else:
            st.write("No goals.")
        if view["cards"]:
            st.markdown("**Cards**")
            st.dataframe(pd.DataFrame(view["cards"]), hide_index=True,
                         use_container_width=True)
    with right:
        if view["formation"]:
            st.markdown(f"**Starting XI** — formation `{view['formation']}`")
            st.dataframe(pd.DataFrame([
                {"#": p["shirt"], "Pos": p["position"], "Player": p["name"]}
                for p in view["starting_xi"]
            ]), hide_index=True, use_container_width=True)
        else:
            st.info("Lineup unavailable (FIFA data not loaded).")

with tab_raw:
    st.markdown("Explore the underlying JSON.")
    which = st.radio("Dataset", ["matches", "summary", "discipline", "lineups"],
                     horizontal=True)
    st.json(data[which])
