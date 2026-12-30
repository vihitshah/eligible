"""Deadline priority queue (heap) over catalog entries."""
from __future__ import annotations

import heapq
import re
from datetime import date

from .models import Opportunity

_ISO_DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")


def parse_deadline(text: str) -> date | None:
    """First ISO date in the deadline text, or None if unstated."""
    m = _ISO_DATE.search(text or "")
    if not m:
        return None
    return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))


def upcoming_deadlines(
    opportunities: list[Opportunity], today: date | None = None
) -> list[tuple[date, Opportunity]]:
    today = today or date.today()
    heap: list[tuple[date, int, Opportunity]] = []
    for i, opp in enumerate(opportunities):
        d = parse_deadline(opp.deadline)
        if d and d >= today and opp.is_open:
            heapq.heappush(heap, (d, i, opp))
    result = []
    while heap:
        d, _, opp = heapq.heappop(heap)
        result.append((d, opp))
    return result
