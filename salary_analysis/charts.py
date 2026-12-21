"""Static charts for the salary report (PNG, matplotlib)."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

INK = "#1F4D3A"
BRASS = "#B07D1A"
ALERT = "#A23B2A"
PAPER = "#FAF7F0"
RULE = "#D9D2C3"
MUTED = "#6B6459"


def _style(ax) -> None:
    ax.set_facecolor(PAPER)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(RULE)
    ax.tick_params(colors=MUTED, labelsize=10)
    if ax.get_xscale() == "linear":
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.grid(axis="x", color=RULE, linewidth=0.8)
    ax.set_axisbelow(True)


def ranked_salaries(df: pd.DataFrame, path: Path) -> Path:
    data = df.sort_values("salary")
    median = df["salary"].median()
    fig, ax = plt.subplots(figsize=(9, 4.8), facecolor=PAPER)
    colors = [INK if v >= median else BRASS for v in data["salary"]]
    bars = ax.barh(data["name"], data["salary"], color=colors, height=0.6)
    ax.axvline(median, color=MUTED, linestyle="--", linewidth=1)
    ax.text(median, len(data) - 0.35, f" median {median:,.0f}", color=MUTED, fontsize=9, va="bottom")
    for bar, v in zip(bars, data["salary"]):
        ax.text(v - 120, bar.get_y() + bar.get_height() / 2, f"{v:,.0f}", ha="right", va="center", color="white", fontsize=10, fontweight="bold")
    _style(ax)
    ax.set_xlabel("Monthly salary", color=MUTED)
    ax.set_title("Salaries ranked against the team median", loc="left", color=INK, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=200, facecolor=PAPER)
    plt.close(fig)
    return path


def deviation_from_median(comparison: pd.DataFrame, path: Path) -> Path:
    data = comparison.sort_values("vs_median")
    fig, ax = plt.subplots(figsize=(9, 4.8), facecolor=PAPER)
    colors = [INK if v >= 0 else BRASS for v in data["vs_median"]]
    ax.barh(data["name"], data["vs_median"], color=colors, height=0.6)
    ax.axvline(0, color=MUTED, linewidth=1)
    for y, (v, pct) in enumerate(zip(data["vs_median"], data["vs_median_pct"])):
        ax.text(v + (60 if v >= 0 else -60), y, f"{v:+,.0f} ({pct:+.1f}%)", ha="left" if v >= 0 else "right", va="center", color=INK, fontsize=9)
    lim = max(abs(data["vs_median"]).max() * 1.6, 1)
    ax.set_xlim(-lim, lim)
    _style(ax)
    ax.set_xlabel("Difference from team median", color=MUTED)
    ax.set_title("Who sits above and below the median", loc="left", color=INK, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=200, facecolor=PAPER)
    plt.close(fig)
    return path


def cleaning_impact(raw: pd.DataFrame, clean: pd.DataFrame, audit: pd.DataFrame, path: Path) -> Path:
    """Raw vs cleaned salaries on a log scale, so an entry error is visible."""
    raw_vals = pd.to_numeric(raw["salary"], errors="coerce").dropna()
    fig, ax = plt.subplots(figsize=(9, 3.6), facecolor=PAPER)
    ax.scatter(raw_vals, [1] * len(raw_vals), s=90, color=RULE, edgecolor=MUTED, zorder=2, label="raw records")
    ax.scatter(clean["salary"], [0] * len(clean), s=90, color=INK, zorder=3, label="after cleaning")
    for _, row in audit.iterrows():
        if pd.notna(row["salary"]):
            ax.scatter([row["salary"]], [1], s=160, facecolor="none", edgecolor=ALERT, linewidth=2, zorder=4)
            ax.annotate(f"row {row['source_row']}: {row['name']} {row['salary']:,.0f}\n{row['issue'].replace('_', ' ')}",
                        (row["salary"], 1), xytext=(0, 14), textcoords="offset points", ha="center", fontsize=8, color=ALERT)
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_yticks([0, 1], ["cleaned", "raw"])
    ax.set_ylim(-0.6, 1.9)
    _style(ax)
    ax.set_xlabel("Salary (log scale)", color=MUTED)
    ax.set_title(f"Cleaning: {len(raw)} raw records -> {len(clean)} employees", loc="left", color=INK, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=200, facecolor=PAPER)
    plt.close(fig)
    return path
