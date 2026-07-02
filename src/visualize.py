"""Render comparison charts from World Cup 2026 data."""
from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")  # headless, no display needed
import matplotlib.pyplot as plt  # noqa: E402

from src.transform import team_matches  # noqa: E402
from src.analyze import summarize_team  # noqa: E402

TEAM_COLORS = {"Brazil": "#2f9e41", "Norway": "#c8102e"}


def goals_series(records: list[dict]) -> tuple[list[str], list[int], list[int]]:
    labels = [f"vs {r['opponent']}" for r in records]
    gf = [r["goals_for"] for r in records]
    ga = [r["goals_against"] for r in records]
    return labels, gf, ga


def _goals_per_game(raw, teams, out_path):
    fig, axes = plt.subplots(1, len(teams), figsize=(11, 4.2), sharey=True)
    for ax, team in zip(axes, teams):
        labels, gf, ga = goals_series(team_matches(raw, team))
        x = range(len(labels))
        ax.bar([i - 0.2 for i in x], gf, width=0.4, label="For",
               color=TEAM_COLORS.get(team, "#333"))
        ax.bar([i + 0.2 for i in x], ga, width=0.4, label="Against",
               color="#bbbbbb")
        ax.set_title(f"{team}: goals per game")
        ax.set_xticks(list(x))
        ax.set_xticklabels(labels, rotation=20, ha="right", fontsize=8)
        ax.legend(fontsize=8)
    fig.suptitle("Tournament goals: for vs against", fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_path, dpi=130)
    plt.close(fig)


def _half_split(raw, teams, out_path):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    cats = ["1H scored", "2H scored", "1H conceded", "2H conceded"]
    x = range(len(cats))
    width = 0.38
    for i, team in enumerate(teams):
        s = summarize_team(team_matches(raw, team))
        vals = [s["first_half_scored"], s["second_half_scored"],
                s["first_half_conceded"], s["second_half_conceded"]]
        ax.bar([p + (i - 0.5) * width for p in x], vals, width=width,
               label=team, color=TEAM_COLORS.get(team, "#333"))
    ax.set_xticks(list(x))
    ax.set_xticklabels(cats)
    ax.set_ylabel("Goals")
    ax.set_title("Goal timing: first vs second half", fontweight="bold")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=130)
    plt.close(fig)


def _cumulative_gd(raw, teams, out_path):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for team in teams:
        recs = team_matches(raw, team)
        cum, running = [], 0
        for r in recs:
            running += r["goals_for"] - r["goals_against"]
            cum.append(running)
        ax.plot(range(1, len(cum) + 1), cum, marker="o", label=team,
                color=TEAM_COLORS.get(team, "#333"), linewidth=2)
    ax.axhline(0, color="#999", linewidth=0.8)
    ax.set_xlabel("Match number")
    ax.set_ylabel("Cumulative goal difference")
    ax.set_title("Form trajectory (cumulative goal difference)",
                 fontweight="bold")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=130)
    plt.close(fig)


def render_discipline(discipline_by_team: dict, out_path: str) -> str:
    """Grouped bars of yellow vs red cards per team. Returns the output path."""
    teams = list(discipline_by_team.keys())
    cats = ["Yellow", "Red"]
    x = range(len(cats))
    width = 0.38
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for i, team in enumerate(teams):
        d = discipline_by_team[team]
        vals = [d.get("yellow", 0), d.get("red", 0)]
        ax.bar([p + (i - 0.5) * width for p in x], vals, width=width,
               label=team, color=TEAM_COLORS.get(team, "#333"))
    ax.set_xticks(list(x))
    ax.set_xticklabels(cats)
    ax.set_ylabel("Cards (tournament total)")
    ax.set_title("Discipline: cards by type", fontweight="bold")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=130)
    plt.close(fig)
    return out_path


def render_charts(
    raw: dict, out_dir: str, teams: tuple[str, str] = ("Brazil", "Norway")
) -> list[str]:
    os.makedirs(out_dir, exist_ok=True)
    p1 = os.path.join(out_dir, "goals_per_game.png")
    p2 = os.path.join(out_dir, "half_split.png")
    p3 = os.path.join(out_dir, "cumulative_gd.png")
    _goals_per_game(raw, teams, p1)
    _half_split(raw, teams, p2)
    _cumulative_gd(raw, teams, p3)
    return [p1, p2, p3]
