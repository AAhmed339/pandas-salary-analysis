"""Load and clean employee salary records.

Every row that is removed or flagged is written to an audit log, so the
cleaned table can always be traced back to the raw file.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = ("name", "salary")

# A salary more than this many times the team median is treated as a
# data-entry error (for example an extra pair of zeros), not a real pay level.
IMPLAUSIBLE_MULTIPLE = 10


class SalaryDataError(ValueError):
    """Raised when the input cannot be turned into a valid salary table."""


@dataclass
class CleaningResult:
    raw: pd.DataFrame
    clean: pd.DataFrame
    audit: pd.DataFrame = field(default_factory=pd.DataFrame)

    @property
    def removed(self) -> int:
        return len(self.raw) - len(self.clean)


def load_salaries(path: str | Path) -> pd.DataFrame:
    """Read a salary table from Excel or CSV."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Salary file not found: {path}")
    if path.suffix.lower() in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path)
    raise SalaryDataError(f"Unsupported file type: {path.suffix}")


def _normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [str(c).strip().lower() for c in out.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in out.columns]
    if missing:
        raise SalaryDataError(f"Missing required column(s): {', '.join(missing)}")
    return out


def clean_salaries(raw: pd.DataFrame) -> CleaningResult:
    """Validate, de-duplicate and sanity-check a salary table.

    Rules, applied in order:
      1. Names are trimmed and title-cased; blank names are dropped.
      2. Salaries are coerced to numbers; missing or non-positive values are dropped.
      3. A salary above IMPLAUSIBLE_MULTIPLE x the median is dropped as an
         entry error (the median is used because one bad value barely moves it).
      4. Repeated names keep their first record (the original entry).
    """
    df = _normalise_columns(raw)
    df = df.assign(source_row=range(2, len(df) + 2))  # Excel row numbers
    df["name"] = df["name"].astype("string").str.strip().str.title()
    df["salary"] = pd.to_numeric(df["salary"], errors="coerce")

    log: list[dict] = []

    def drop(mask: pd.Series, reason: str) -> None:
        nonlocal df
        for _, row in df[mask].iterrows():
            log.append(
                {
                    "source_row": int(row["source_row"]),
                    "name": row["name"] if pd.notna(row["name"]) else "",
                    "salary": row["salary"],
                    "issue": reason,
                }
            )
        df = df[~mask]

    drop(df["name"].isna() | (df["name"] == ""), "missing_name")
    drop(df["salary"].isna(), "invalid_salary")
    drop(df["salary"] <= 0, "non_positive_salary")
    if not df.empty:
        ceiling = df["salary"].median() * IMPLAUSIBLE_MULTIPLE
        drop(df["salary"] > ceiling, "implausible_salary")

    drop(df.duplicated(subset="name", keep="first"), "duplicate_name")

    if df.empty:
        raise SalaryDataError("No valid salary records remain after cleaning.")

    clean = df.drop(columns="source_row").reset_index(drop=True)
    clean["salary"] = clean["salary"].astype("int64") if (clean["salary"] % 1 == 0).all() else clean["salary"]
    audit = pd.DataFrame(log, columns=["source_row", "name", "salary", "issue"])
    return CleaningResult(raw=raw.copy(), clean=clean, audit=audit)
