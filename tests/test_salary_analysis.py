from pathlib import Path

import pandas as pd
import pytest

from salary_analysis import clean_salaries, compare_to_team, load_salaries, summarize, top_earners
from salary_analysis.__main__ import build, main
from salary_analysis.analysis import above_threshold
from salary_analysis.cleaning import SalaryDataError

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "employees_updated.xlsx"


@pytest.fixture(scope="module")
def result():
    return clean_salaries(load_salaries(DATA))


def test_entry_error_removed_and_logged(result):
    assert len(result.raw) == 7
    assert len(result.clean) == 6
    assert result.clean["name"].is_unique
    assert result.audit.to_dict("records") == [
        {"source_row": 8, "name": "Noor", "salary": 900000, "issue": "implausible_salary"}
    ]


def test_summary_matches_original_report(result):
    """The cleaned figures must agree with salary_summary_report.xlsx."""
    original = pd.read_excel(ROOT / "salary_summary_report.xlsx").iloc[0].tolist()
    s = summarize(result.clean)
    assert [s["employees"], s["mean"], s["max"], s["min"]] == original
    assert s["median"] == 8250
    assert s["highest_paid"] == ["Ahmed", "Ali"]
    assert s["lowest_paid"] == ["Khaled"]


def test_comparison_to_median(result):
    cmp = compare_to_team(result.clean).set_index("name")
    assert cmp.loc["Khaled", "vs_median"] == -2250
    assert cmp.loc["Khaled", "vs_median_pct"] == -27.3
    assert cmp.loc["Ahmed", "rank"] == cmp.loc["Ali", "rank"] == 1
    assert cmp["vs_mean"].sum() == pytest.approx(0)


def test_filters(result):
    assert set(above_threshold(result.clean, 8000)["name"]) == {"Ahmed", "Ali", "Sara"}
    assert top_earners(result.clean, 2)["salary"].tolist() == [9000, 9000]
    with pytest.raises(ValueError):
        top_earners(result.clean, 0)


def test_messy_input_is_cleaned():
    raw = pd.DataFrame(
        {" Name ": ["  sara ", "Omar", None, "Lina", "SARA", "Huda"],
         "Salary": ["8500", "abc", 7000, -1, 9000, 7200]}
    )
    res = clean_salaries(raw)
    assert res.clean["name"].tolist() == ["Sara", "Huda"]
    assert set(res.audit["issue"]) == {"invalid_salary", "missing_name", "non_positive_salary", "duplicate_name"}


def test_missing_column_raises():
    with pytest.raises(SalaryDataError, match="salary"):
        clean_salaries(pd.DataFrame({"name": ["A"]}))


def test_all_invalid_raises():
    with pytest.raises(SalaryDataError):
        clean_salaries(pd.DataFrame({"name": ["A"], "salary": [0]}))


def test_build_writes_outputs(tmp_path):
    payload = build(DATA, tmp_path / "reports", tmp_path / "site")
    assert payload["summary"]["employees"] == 6
    for f in ["salary_analysis_report.xlsx", "figures/ranked_salaries.png",
              "figures/deviation_from_median.png", "figures/cleaning_impact.png"]:
        assert (tmp_path / "reports" / f).stat().st_size > 0
    sheets = pd.read_excel(tmp_path / "reports" / "salary_analysis_report.xlsx", sheet_name=None)
    assert set(sheets) == {"summary", "comparison", "clean_data", "cleaning_log"}
    assert (tmp_path / "site" / "data.js").read_text(encoding="utf-8").startswith("window.SALARY_DATA")


def test_cli_reports_missing_file(tmp_path, capsys):
    assert main(["--input", str(tmp_path / "nope.xlsx"), "--out", str(tmp_path)]) == 1
    assert "not found" in capsys.readouterr().err
