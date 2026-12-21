"""Build the salary report: cleaned workbook, charts and website data.

    python -m salary_analysis [--input employees_updated.xlsx] [--out reports]
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

import pandas as pd

from . import charts
from .analysis import compare_to_team, summarize
from .cleaning import SalaryDataError, clean_salaries, load_salaries

ROOT = Path(__file__).resolve().parent.parent


def build(input_path: Path, out_dir: Path, site_dir: Path | None = None) -> dict:
    raw = load_salaries(input_path)
    result = clean_salaries(raw)
    stats = summarize(result.clean)
    comparison = compare_to_team(result.clean)

    out_dir.mkdir(parents=True, exist_ok=True)
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(exist_ok=True)

    workbook = out_dir / "salary_analysis_report.xlsx"
    with pd.ExcelWriter(workbook) as xw:
        pd.DataFrame([{k: v for k, v in stats.items() if not isinstance(v, list)}]).to_excel(xw, sheet_name="summary", index=False)
        comparison.to_excel(xw, sheet_name="comparison", index=False)
        result.clean.to_excel(xw, sheet_name="clean_data", index=False)
        result.audit.to_excel(xw, sheet_name="cleaning_log", index=False)

    charts.ranked_salaries(result.clean, fig_dir / "ranked_salaries.png")
    charts.deviation_from_median(comparison, fig_dir / "deviation_from_median.png")
    charts.cleaning_impact(result.raw, result.clean, result.audit, fig_dir / "cleaning_impact.png")

    payload = {
        "source": input_path.name,
        "raw_records": len(result.raw),
        "summary": stats,
        "employees": comparison.to_dict(orient="records"),
        "audit": result.audit.astype(object).where(result.audit.notna(), None).to_dict(orient="records"),
    }
    if site_dir is not None:
        (site_dir / "figures").mkdir(parents=True, exist_ok=True)
        for png in fig_dir.glob("*.png"):
            shutil.copyfile(png, site_dir / "figures" / png.name)
        (site_dir / "data.js").write_text(
            "window.SALARY_DATA = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8"
        )
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input", type=Path, default=ROOT / "employees_updated.xlsx")
    parser.add_argument("--out", type=Path, default=ROOT / "reports")
    parser.add_argument("--site", type=Path, default=ROOT / "site")
    args = parser.parse_args(argv)
    try:
        payload = build(args.input, args.out, args.site)
    except (FileNotFoundError, SalaryDataError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    s = payload["summary"]
    print(f"{payload['raw_records']} raw records -> {s['employees']} employees "
          f"| mean {s['mean']:,.0f} | median {s['median']:,.0f} | range {s['min']:,.0f}-{s['max']:,.0f}")
    print(f"report written to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
