from __future__ import annotations

import csv
from pathlib import Path

from .models import Opportunity

DEFAULT_CATALOG = Path(__file__).resolve().parents[2] / "data" / "catalog.csv"


def load_catalog(path: Path | str = DEFAULT_CATALOG) -> list[Opportunity]:
    with open(path, newline="", encoding="utf-8") as f:
        return [Opportunity(**row) for row in csv.DictReader(f)]


def filter_catalog(
    opportunities: list[Opportunity],
    *,
    type: str | None = None,
    status: str | None = None,
    authorization: str | None = None,
    query: str | None = None,
) -> list[Opportunity]:
    result = opportunities
    if type:
        result = [o for o in result if o.type == type]
    if status:
        result = [o for o in result if o.status.startswith(status)]
    if authorization:
        result = [o for o in result if o.authorization == authorization]
    if query:
        q = query.lower()
        result = [
            o for o in result
            if q in o.organization.lower() or q in o.program.lower()
        ]
    return result
