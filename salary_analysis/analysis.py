"""Descriptive statistics and employee-to-team comparisons."""

from __future__ import annotations

import pandas as pd


def summarize(df: pd.DataFrame) -> dict:
    """Headline payroll figures for a cleaned salary table."""
    s = df["salary"]
    return {
        "employees": int(s.count()),
        "total_payroll": float(s.sum()),
        "mean": float(s.mean()),
        "median": float(s.median()),
        "std": float(s.std(ddof=1)) if s.count() > 1 else 0.0,
        "min": float(s.min()),
        "max": float(s.max()),
        "range": float(s.max() - s.min()),
        "q1": float(s.quantile(0.25)),
        "q3": float(s.quantile(0.75)),
        "highest_paid": df.loc[s == s.max(), "name"].tolist(),
        "lowest_paid": df.loc[s == s.min(), "name"].tolist(),
    }


def compare_to_team(df: pd.DataFrame) -> pd.DataFrame:
    """Each employee's salary against the team median and mean."""
    s = df["salary"]
    median, mean = s.median(), s.mean()
    out = df[["name", "salary"]].copy()
    out["rank"] = s.rank(ascending=False, method="min").astype(int)
    out["vs_median"] = s - median
    out["vs_median_pct"] = ((s / median - 1) * 100).round(1)
    out["vs_mean"] = s - mean
    out["band"] = pd.cut(
        s,
        bins=[-float("inf"), s.quantile(0.25), s.quantile(0.75), float("inf")],
        labels=["lower quartile", "middle 50%", "upper quartile"],
        include_lowest=True,
    ).astype(str)
    return out.sort_values(["rank", "name"]).reset_index(drop=True)


def top_earners(df: pd.DataFrame, n: int = 2) -> pd.DataFrame:
    if n < 1:
        raise ValueError("n must be at least 1")
    return df.sort_values("salary", ascending=False).head(n).reset_index(drop=True)


def above_threshold(df: pd.DataFrame, threshold: float) -> pd.DataFrame:
    return df[df["salary"] > threshold].reset_index(drop=True)
