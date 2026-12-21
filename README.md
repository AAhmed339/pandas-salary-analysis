# Pandas Salary Analysis

**English** | [العربية](README.ar.md)

Cleaning, checking and comparing an employee salary file with Python and pandas, published as an interactive bilingual salary ledger.

[![Test and publish report](https://github.com/AAhmed339/pandas-salary-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/AAhmed339/pandas-salary-analysis/actions/workflows/ci.yml)

**Live report:** https://aahmed339.github.io/pandas-salary-analysis/

![Salary Ledger, English view](docs/screenshots/preview-en.png)

## Business problem

Payroll files are often edited by hand. A repeated row or an extra pair of zeros changes the average, the maximum and every comparison built on them, and nobody notices until the report is already out. This project takes a small salary file, finds those errors, documents each removed row, and only then reports the figures.

## Objectives

- Load the salary file and validate its structure.
- Clean names and salary values with explicit, testable rules.
- Keep an audit log of every removed row and the reason.
- Summarise payroll and compare each employee with the team median.
- Publish the results as an Excel workbook, charts and a web page.

## Screenshots

| Arabic (RTL) | Mobile |
|---|---|
| ![Arabic view](docs/screenshots/preview-ar.png) | ![Mobile Arabic view](docs/screenshots/mobile-ar.png) |

Filtering salaries above 8,000, lowest first:

![Filter above 8,000](docs/screenshots/filter-above-8000.png)

## Main features

- **Cleaning with an audit trail**: trims and normalises names, converts salaries to numbers, removes missing, zero or negative values, flags implausible salaries and removes duplicate names. Each removed row is logged with its Excel row number.
- **Analysis**: employee count, total payroll, mean, median, standard deviation, quartiles, range, highest and lowest paid.
- **Comparisons**: each employee's rank, difference from the median (amount and %) and difference from the mean, plus a quartile band.
- **Outputs**: a multi-sheet Excel report, three PNG charts and a static website.
- **Salary Ledger website**: Arabic and English with full RTL/LTR switching, salary threshold filter, name search, sort order, loading and error states, and a mobile layout.

## Analytical findings

From `employees_updated.xlsx` (7 raw records):

| Measure | Value |
|---|---|
| Employees after cleaning | 6 |
| Total monthly payroll | 48,000 |
| Median salary | 8,250 |
| Mean salary | 8,000 |
| Range | 6,000 to 9,000 |
| Middle 50% | 7,625 to 8,875 |

- **One entry error removed.** Row 8 (Noor, 900,000) is more than 100 times the median. Noor already has a valid record of 8,000, so the row is a mistyped duplicate. Left in, it would push the average to about 135,000.
- **The mean sits below the median.** Khaled's 6,000 is 2,250 (27.3%) below the median and pulls the average down, so the median is the fairer reference for this team.
- **Pay is tightly grouped at the top.** Ahmed and Ali share the highest salary (9,000), and Sara follows at 8,500. Five of six employees fall within 1,500 of each other.
- The cleaned figures match the original `salary_summary_report.xlsx` (6 employees, average 8,000, maximum 9,000, minimum 6,000).

![Ranked salaries](reports/figures/ranked_salaries.png)
![Cleaning impact](reports/figures/cleaning_impact.png)

## Dataset

| File | Content |
|---|---|
| `employees_updated.xlsx` | Raw data: `name`, `salary` (7 rows). The file is used as is and never overwritten. |
| `salary_summary_report.xlsx` | Summary from the original notebook. |
| `Ahmed_2.ipynb` | The original exploration notebook. |
| `reports/salary_analysis_report.xlsx` | Generated: `summary`, `comparison`, `clean_data`, `cleaning_log` sheets. |

This is a small practice dataset. The currency is not recorded in the file, so figures are shown as plain numbers.

## Technologies

Python 3.10+, pandas, openpyxl, matplotlib, pytest, HTML/CSS/JavaScript, GitHub Actions and GitHub Pages.

## Project structure

```
salary_analysis/      cleaning, analysis, charts and the build command
tests/                automated tests
site/                 Salary Ledger web page
reports/              generated workbook and charts
docs/screenshots/     screenshots of the web page
```

## Installation and usage

```bash
git clone https://github.com/AAhmed339/pandas-salary-analysis.git
cd pandas-salary-analysis
pip install -r requirements-dev.txt

python -m salary_analysis                      # rebuild reports/ and site/data.js
python -m salary_analysis --input other.xlsx   # any .xlsx or .csv with name and salary columns
pytest -q                                      # run the tests
```

Open `site/index.html` in a browser to view the ledger locally. Add `?lang=ar` to the address to open it in Arabic.

## Tests

Nine tests cover the cleaning rules on the real file and on deliberately messy input, agreement with the original summary report, median comparisons, filters, the generated outputs and the command-line error handling. They run on every push through GitHub Actions.

## Author

**Ahmed Aljabri**
Data Analytics | Business Intelligence | Artificial Intelligence

- GitHub: https://github.com/AAhmed339
- Portfolio: https://aahmed339.github.io
