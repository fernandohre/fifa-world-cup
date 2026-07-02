"""Internationalization for the dashboard (EN-US / PT-BR).

`t(key, lang)` looks up a UI string; falls back to English, then to the key
itself. Helper functions localize data-derived tokens (team names, result
codes, position codes) without changing the underlying data.
"""
from __future__ import annotations

# Display label -> internal language code (used by the dashboard selector).
LANGUAGES = {
    "English (EN-US)": "en",
    "Português (PT-BR)": "pt",
}

DEFAULT_LANG = "en"

TRANSLATIONS: dict[str, dict[str, str]] = {
    "subtitle_stage": {
        "en": "WC2026 · Round of 16",
        "pt": "Copa 2026 · Oitavas de final",
    },
    "caption": {
        "en": "Tournament form heading into the July 5 knockout tie. "
              "Goals/results from openfootball; cards + lineups from the FIFA API.",
        "pt": "Campanha das seleções antes do mata-mata de 5 de julho. "
              "Gols/resultados do openfootball; cartões + escalações da API da FIFA.",
    },
    "language": {"en": "Language", "pt": "Idioma"},
    "no_data_warning": {
        "en": "No processed data found. Generate it now (downloads + caches).",
        "pt": "Nenhum dado encontrado. Gere agora (baixa e salva em cache).",
    },
    "generate_data": {"en": "Generate data", "pt": "Gerar dados"},
    "spinner": {"en": "Running the pipeline…", "pt": "Executando o pipeline…"},
    "at_a_glance": {"en": "At a glance", "pt": "Resumo"},
    "metric_form": {"en": "Form", "pt": "Campanha"},
    "metric_goals_for": {"en": "Goals for", "pt": "Gols marcados"},
    "metric_goals_against": {"en": "Goals against", "pt": "Gols sofridos"},
    "metric_cards_per_game": {"en": "Cards / game", "pt": "Cartões / jogo"},
    # tabs
    "tab_overview": {"en": "Overview", "pt": "Visão geral"},
    "tab_timing": {"en": "Goal timing", "pt": "Tempo dos gols"},
    "tab_discipline": {"en": "Discipline", "pt": "Disciplina"},
    "tab_match": {"en": "Match explorer", "pt": "Explorar jogos"},
    "tab_raw": {"en": "Raw data", "pt": "Dados brutos"},
    # overview
    "goals_per_game": {
        "en": "Goals for vs against, per game",
        "pt": "Gols marcados vs sofridos, por jogo",
    },
    "series_for": {"en": "For", "pt": "Marcados"},
    "series_against": {"en": "Against", "pt": "Sofridos"},
    "form_trajectory": {
        "en": "Form trajectory (cumulative goal difference)",
        "pt": "Trajetória (saldo de gols acumulado)",
    },
    # timing
    "half_split_title": {
        "en": "First-half vs second-half goals",
        "pt": "Gols no 1º vs 2º tempo",
    },
    "1h_scored": {"en": "1H scored", "pt": "1ºT marcados"},
    "2h_scored": {"en": "2H scored", "pt": "2ºT marcados"},
    "1h_conceded": {"en": "1H conceded", "pt": "1ºT sofridos"},
    "2h_conceded": {"en": "2H conceded", "pt": "2ºT sofridos"},
    # discipline
    "cards_unavailable": {
        "en": "FIFA cards data unavailable — run the pipeline with network "
              "access to populate discipline.",
        "pt": "Dados de cartões da FIFA indisponíveis — rode o pipeline com "
              "acesso à internet para preencher a disciplina.",
    },
    "cards_by_type": {
        "en": "Cards by type (tournament total)",
        "pt": "Cartões por tipo (total no torneio)",
    },
    "yellow": {"en": "Yellow", "pt": "Amarelo"},
    "red": {"en": "Red", "pt": "Vermelho"},
    "cards_per_match": {"en": "Cards per match", "pt": "Cartões por jogo"},
    "col_bookings": {"en": "Bookings", "pt": "Cartões"},
    # match explorer
    "match_drill": {"en": "Drill into a single match", "pt": "Detalhes de um jogo"},
    "label_team": {"en": "Team", "pt": "Seleção"},
    "label_match": {"en": "Match", "pt": "Jogo"},
    "result_vs": {"en": "Result vs {opp}", "pt": "Resultado vs {opp}"},
    "goal_timeline": {"en": "Goal timeline", "pt": "Cronologia dos gols"},
    "no_goals": {"en": "No goals.", "pt": "Sem gols."},
    "cards_label": {"en": "Cards", "pt": "Cartões"},
    "starting_xi": {"en": "Starting XI — formation", "pt": "Escalação — formação"},
    "lineup_unavailable": {
        "en": "Lineup unavailable (FIFA data not loaded).",
        "pt": "Escalação indisponível (dados da FIFA não carregados).",
    },
    "side_for": {"en": "⚽ for", "pt": "⚽ a favor"},
    "side_against": {"en": "conceded", "pt": "sofrido"},
    # column headers
    "col_opponent": {"en": "Opponent", "pt": "Adversário"},
    "col_date": {"en": "Date", "pt": "Data"},
    "col_result": {"en": "Result", "pt": "Resultado"},
    "col_score": {"en": "Score", "pt": "Placar"},
    "col_stage": {"en": "Stage", "pt": "Fase"},
    "col_team": {"en": "Team", "pt": "Seleção"},
    "col_yellow": {"en": "Yellow", "pt": "Amarelos"},
    "col_red": {"en": "Red", "pt": "Vermelhos"},
    "col_minute": {"en": "Minute", "pt": "Minuto"},
    "col_half": {"en": "Half", "pt": "Tempo"},
    "col_scorer": {"en": "Scorer", "pt": "Autor"},
    "col_side": {"en": "Side", "pt": "Time"},
    "col_num": {"en": "#", "pt": "#"},
    "col_pos": {"en": "Pos", "pt": "Pos"},
    "col_player": {"en": "Player", "pt": "Jogador"},
    # raw
    "raw_intro": {
        "en": "Explore the underlying JSON.",
        "pt": "Explore os dados em JSON.",
    },
    "label_dataset": {"en": "Dataset", "pt": "Conjunto de dados"},
    # stage values (from data)
    "group": {"en": "group", "pt": "grupos"},
    "knockout": {"en": "knockout", "pt": "mata-mata"},
}

_TEAM_NAMES = {
    "Brazil": {"en": "Brazil", "pt": "Brasil"},
    "Norway": {"en": "Norway", "pt": "Noruega"},
}

_RESULTS = {
    "W": {"en": "W", "pt": "V"},
    "D": {"en": "D", "pt": "E"},
    "L": {"en": "L", "pt": "D"},
}

_POSITIONS = {
    "GK": {"en": "GK", "pt": "GOL"},
    "DEF": {"en": "DEF", "pt": "ZAG"},
    "MID": {"en": "MID", "pt": "MEI"},
    "FWD": {"en": "FWD", "pt": "ATA"},
}


def _lookup(table: dict, key: str, lang: str, default: str) -> str:
    entry = table.get(key)
    if entry is None:
        return default
    return entry.get(lang, entry.get(DEFAULT_LANG, default))


def t(key: str, lang: str = DEFAULT_LANG) -> str:
    return _lookup(TRANSLATIONS, key, lang, key)


def team_name(team: str, lang: str = DEFAULT_LANG) -> str:
    return _lookup(_TEAM_NAMES, team, lang, team)


def result_label(code: str, lang: str = DEFAULT_LANG) -> str:
    return _lookup(_RESULTS, code, lang, code)


def position_label(code: str, lang: str = DEFAULT_LANG) -> str:
    return _lookup(_POSITIONS, code, lang, code)
