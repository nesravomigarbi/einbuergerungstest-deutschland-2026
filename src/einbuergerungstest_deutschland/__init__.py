"""Official Einbürgerungstest / Leben in Deutschland question catalogue (460 questions) and Destatis naturalisation statistics 2025 as CSV."""

from __future__ import annotations

import csv
import io
from functools import lru_cache
from importlib.resources import files
from pathlib import Path
from typing import Dict, List, Optional

__version__ = "1.0.0"
__author__ = "Nesra Vomigarbi"
__doi__ = "10.5281/zenodo.24777935"
DOI = "10.5281/zenodo.24777935"
CONCEPT_DOI = "10.5281/zenodo.24777934"
HOMEPAGE = "https://einbuergerungstest-pruefung.de/en/"
TABLES = ["antraege_verfahren_einbuergerungen_2025_laender", "bevoelkerung_auslaender_einbuergerungen_1961_2025", "einbuergerungen_2025_alter_geschlecht", "einbuergerungen_2025_aufenthaltsdauer", "einbuergerungen_2025_bundesland_staatsangehoerigkeit_geschlecht", "einbuergerungen_2025_rechtsgrund", "einbuergerungen_bundeslaender_2021_2025", "einbuergerungen_staatsangehoerigkeit_2021_2025", "einbuergerungstest_fakten", "einbuergerungstest_fragen_offiziell", "einbuergerungstest_fragenkatalog_uebersicht", "lid_test_ergebnisse_2009_2025", "quellen", "verfahrenserledigungen_2025_laender_art"]
QUESTIONS_TABLE = "einbuergerungstest_fragen_offiziell"

Row = Dict[str, str]


def _read_text(name: str) -> str:
    resource = files("einbuergerungstest_deutschland").joinpath("data", name + ".csv")
    if resource.is_file():
        return resource.read_text(encoding="utf-8")
    # source checkout: data/ lives at the repository root
    return (Path(__file__).resolve().parents[2] / "data" / (name + ".csv")).read_text(encoding="utf-8")


def raw_csv(name: str) -> str:
    """Return one bundled CSV file as text."""
    if name.endswith(".csv"):
        name = name[:-4]
    if name not in TABLES:
        raise KeyError(f"unknown table: {name} (see TABLES)")
    return _read_text(name)


@lru_cache(maxsize=None)
def _table(name: str) -> tuple:
    return tuple(csv.DictReader(io.StringIO(raw_csv(name))))


def table(name: str) -> List[Row]:
    """Return one bundled CSV file as a list of dicts (all values are strings)."""
    return [dict(row) for row in _table(name[:-4] if name.endswith(".csv") else name)]


def questions(bundesland: Optional[str] = None) -> List[Row]:
    """All 460 catalogue questions, or the 10 state questions of one Land."""
    rows = table(QUESTIONS_TABLE)
    if bundesland is None:
        return rows
    key = bundesland.strip().lower()
    if key in ("bundesweit", "allgemein", "i"):
        return [r for r in rows if r["teil"] == "I"]
    selected = [r for r in rows if r["bundesland"].lower() == key]
    if not selected:
        raise ValueError(f"unknown Bundesland: {bundesland} (see bundeslaender())")
    return selected


def question(frage_id: str) -> Optional[Row]:
    """One question by its ID, e.g. 'DE-ALLG-001'."""
    for row in table(QUESTIONS_TABLE):
        if row["frage_id"] == frage_id:
            return row
    return None


def bundeslaender() -> List[str]:
    """The 16 Länder that have state-specific questions."""
    return sorted({r["bundesland"] for r in table(QUESTIONS_TABLE) if r["bundesland"]})


__all__ = ["DOI", "CONCEPT_DOI", "HOMEPAGE", "TABLES", "raw_csv", "table", "questions", "question", "bundeslaender"]
