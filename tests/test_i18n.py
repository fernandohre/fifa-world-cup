from src.i18n import t, LANGUAGES, team_name, result_label, position_label


def test_t_returns_language_specific_string():
    assert t("tab_overview", "en") == "Overview"
    assert t("tab_overview", "pt") == "Visão geral"


def test_t_falls_back_to_english_for_unknown_language():
    assert t("tab_overview", "fr") == "Overview"


def test_t_returns_key_when_missing():
    assert t("nonexistent_key", "en") == "nonexistent_key"


def test_languages_mapping_exposes_pt_and_en():
    assert set(LANGUAGES.values()) == {"en", "pt"}


def test_team_name_localized():
    assert team_name("Brazil", "en") == "Brazil"
    assert team_name("Brazil", "pt") == "Brasil"
    assert team_name("Norway", "pt") == "Noruega"


def test_result_label_localized():
    assert result_label("W", "en") == "W"
    assert result_label("W", "pt") == "V"
    assert result_label("D", "pt") == "E"
    assert result_label("L", "pt") == "D"


def test_position_label_localized():
    assert position_label("GK", "en") == "GK"
    assert position_label("GK", "pt") == "GOL"
    assert position_label("FWD", "pt") == "ATA"
