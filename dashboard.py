"""Interactive local dashboard for the Brazil vs Norway WC2026 experiment.

Run with:  streamlit run dashboard.py

Reads the processed JSON in data/processed/. If it's missing, use the button in
the app (or run `python main.py` first) to generate it.
Language (EN-US / PT-BR) is selectable in the sidebar.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src.dashboard_data import load_processed, build_match_view
from src.i18n import (
    LANGUAGES, DEFAULT_LANG, t, team_name, result_label, position_label,
)

TEAMS = ("Brazil", "Norway")
TEAM_COLORS = {"Brazil": "#2f9e41", "Norway": "#c8102e"}

st.set_page_config(page_title="Brazil vs Norway — WC2026", layout="wide")


@st.cache_data
def _load():
    return load_processed()


def _generate_data():
    import main
    main.main()


# ---- Language selector ---------------------------------------------------
choice = st.sidebar.selectbox(t("language", DEFAULT_LANG), list(LANGUAGES.keys()))
lang = LANGUAGES[choice]

data = _load()

st.title(f"🇧🇷 {team_name('Brazil', lang)} vs 🇳🇴 {team_name('Norway', lang)} "
         f"— {t('subtitle_stage', lang)}")
st.caption(t("caption", lang))

if not data["matches"]:
    st.warning(t("no_data_warning", lang))
    if st.button(t("generate_data", lang)):
        with st.spinner(t("spinner", lang)):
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
st.subheader(t("at_a_glance", lang))
cols = st.columns(2)
by_team = {t_["team"]: t_ for t_ in (summary["teams"] if summary else [])}
for col, team in zip(cols, TEAMS):
    s = by_team.get(team, {})
    with col:
        st.markdown(f"### {team_name(team, lang)}")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric(t("metric_form", lang),
                  "".join(result_label(r, lang) for r in s.get("form", [])))
        c2.metric(t("metric_goals_for", lang), s.get("goals_for"))
        c3.metric(t("metric_goals_against", lang), s.get("goals_against"))
        cpg = (discipline["summary"][team]["cards_per_game"] if has_fifa else "—")
        c4.metric(t("metric_cards_per_game", lang), cpg)

# ---- Tabs ----------------------------------------------------------------
tab_overview, tab_timing, tab_disc, tab_match, tab_raw = st.tabs([
    t("tab_overview", lang), t("tab_timing", lang), t("tab_discipline", lang),
    t("tab_match", lang), t("tab_raw", lang),
])

with tab_overview:
    st.markdown(f"#### {t('goals_per_game', lang)}")
    ocols = st.columns(2)
    for col, team in zip(ocols, TEAMS):
        recs = matches[team]
        df = pd.DataFrame({
            t("series_for", lang): [r["goals_for"] for r in recs],
            t("series_against", lang): [r["goals_against"] for r in recs],
        }, index=[f"vs {r['opponent']}" for r in recs])
        with col:
            st.markdown(f"**{team_name(team, lang)}**")
            st.bar_chart(df, color=["#2f9e41", "#bbbbbb"])
            st.dataframe(
                pd.DataFrame([
                    {t("col_opponent", lang): r["opponent"],
                     t("col_date", lang): r["date"],
                     t("col_result", lang): result_label(r["result"], lang),
                     t("col_score", lang): f"{r['goals_for']}-{r['goals_against']}",
                     t("col_stage", lang): t(r["stage"], lang)}
                    for r in recs
                ]),
                hide_index=True, width="stretch",
            )

    st.markdown(f"#### {t('form_trajectory', lang)}")
    gd = {}
    for team in TEAMS:
        run, series = 0, []
        for r in matches[team]:
            run += r["goals_for"] - r["goals_against"]
            series.append(run)
        gd[team_name(team, lang)] = series
    st.line_chart(pd.DataFrame(gd),
                  color=[TEAM_COLORS["Brazil"], TEAM_COLORS["Norway"]])

with tab_timing:
    st.markdown(f"#### {t('half_split_title', lang)}")
    rows = ["first_half_scored", "second_half_scored",
            "first_half_conceded", "second_half_conceded"]
    labels = [t("1h_scored", lang), t("2h_scored", lang),
              t("1h_conceded", lang), t("2h_conceded", lang)]
    df = pd.DataFrame(
        {team_name(tt["team"], lang): [tt[k] for k in rows]
         for tt in summary["teams"]},
        index=labels,
    )
    st.bar_chart(df, color=[TEAM_COLORS["Brazil"], TEAM_COLORS["Norway"]])
    st.dataframe(df, width="stretch")

with tab_disc:
    if not has_fifa:
        st.info(t("cards_unavailable", lang))
    else:
        st.markdown(f"#### {t('cards_by_type', lang)}")
        df = pd.DataFrame(
            {team_name(team, lang): [discipline["summary"][team]["yellow"],
                                     discipline["summary"][team]["red"]]
             for team in TEAMS},
            index=[t("yellow", lang), t("red", lang)],
        )
        st.bar_chart(df, color=[TEAM_COLORS["Brazil"], TEAM_COLORS["Norway"]])
        st.markdown(f"#### {t('cards_per_match', lang)}")
        detail_rows = []
        for team in TEAMS:
            for m in discipline["detail"][team]:
                detail_rows.append({
                    t("col_team", lang): team_name(team, lang),
                    t("col_opponent", lang): m["opponent"],
                    t("col_date", lang): m["date"],
                    t("col_yellow", lang): m["yellow"],
                    t("col_red", lang): m["red"],
                    t("col_bookings", lang): ", ".join(
                        f"{c['player']} {c['minute']} ({t(c['card'], lang)})"
                        for c in m["cards"]) or "—",
                })
        st.dataframe(pd.DataFrame(detail_rows), hide_index=True,
                     width="stretch")

with tab_match:
    st.markdown(f"#### {t('match_drill', lang)}")
    team = st.selectbox(t("label_team", lang), TEAMS,
                        format_func=lambda tm: team_name(tm, lang))
    recs = matches[team]
    idx = st.selectbox(
        t("label_match", lang), range(len(recs)),
        format_func=lambda i: (f"{recs[i]['date']} vs {recs[i]['opponent']} "
                               f"({recs[i]['goals_for']}-{recs[i]['goals_against']})"),
    )
    lineup = lineups[team][idx] if has_fifa else None
    cards = discipline["detail"][team][idx] if has_fifa else None
    view = build_match_view(recs[idx], lineup, cards)

    left, right = st.columns([1, 1])
    with left:
        st.metric(t("result_vs", lang).format(opp=view["opponent"]),
                  f"{view['goals_for']}-{view['goals_against']} "
                  f"({result_label(view['result'], lang)})")
        st.markdown(f"**{t('goal_timeline', lang)}**")
        if view["goals_timeline"]:
            st.dataframe(pd.DataFrame([
                {t("col_minute", lang): g["minute"],
                 t("col_half", lang): g["half"],
                 t("col_scorer", lang): g["scorer"],
                 t("col_side", lang): (t("side_for", lang) if g["side"] == "for"
                                       else t("side_against", lang))}
                for g in view["goals_timeline"]
            ]), hide_index=True, width="stretch")
        else:
            st.write(t("no_goals", lang))
        if view["cards"]:
            st.markdown(f"**{t('cards_label', lang)}**")
            st.dataframe(pd.DataFrame([
                {t("col_minute", lang): c["minute"],
                 t("col_player", lang): c["player"],
                 t("cards_label", lang): t(c["card"], lang)}
                for c in view["cards"]
            ]), hide_index=True, width="stretch")
    with right:
        if view["formation"]:
            st.markdown(f"**{t('starting_xi', lang)}** `{view['formation']}`")
            st.dataframe(pd.DataFrame([
                {t("col_num", lang): p["shirt"],
                 t("col_pos", lang): position_label(p["position"], lang),
                 t("col_player", lang): p["name"]}
                for p in view["starting_xi"]
            ]), hide_index=True, width="stretch")
        else:
            st.info(t("lineup_unavailable", lang))

with tab_raw:
    st.markdown(t("raw_intro", lang))
    which = st.radio(t("label_dataset", lang),
                     ["matches", "summary", "discipline", "lineups"],
                     horizontal=True)
    st.json(data[which])
