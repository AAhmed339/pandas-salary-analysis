"""Salary data cleaning, analysis and reporting built on pandas."""

from .analysis import compare_to_team, summarize, top_earners
from .cleaning import CleaningResult, clean_salaries, load_salaries

__all__ = [
    "CleaningResult",
    "clean_salaries",
    "compare_to_team",
    "load_salaries",
    "summarize",
    "top_earners",
]
__version__ = "1.0.0"
