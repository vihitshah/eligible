# Code Walkthrough

## The one idea
Deterministic rules decide; AI extracts and explains. The LLM never gets
the final say on eligibility — `rules.py` does, from structured fields.

## Data flow
```
data/catalog.csv
  -> catalog.load_catalog()        list[Opportunity]
  -> rules.evaluate(profile, opp)  Verdict(eligible|ineligible|unclear)
  -> deadlines.upcoming_deadlines() heap, soonest first
  -> cli.py                        list / deadlines / check
Later: posting text -> extraction.extract_posting() -> structured fields
       with evidence quotes -> same rules.evaluate()
```

## Files
- `models.py` — frozen dataclasses `Opportunity`, `StudentProfile`,
  `Verdict`; enums for type/authorization/verdict. Frozen = immutable,
  so a verdict can't quietly mutate its inputs.
- `catalog.py` — CSV -> objects; filters are list comprehensions
  (O(n) each; fine at catalog scale, index later if needed).
- `rules.py` — the heart. `AUTHORIZATION_TAXONOMY` maps regex patterns in
  posting language to flags; `_graduation_ok` returns True/False/None
  (None = not stated, which becomes UNCLEAR, never a guessed yes);
  `evaluate` checks status -> graduation -> class year -> authorization,
  collecting reasons and questions_to_ask.
- `deadlines.py` — heap priority queue: push (date, index, opp), pop in
  order. Index breaks ties so Python never compares Opportunity objects.
  Push/pop are O(log n); sorting would be O(n log n) once — the heap wins
  when entries arrive over time (watchlist imports, reminders).
- `extraction.py` — Week 2 contract: every extracted field carries value,
  evidence quote, confidence. Stub raises NotImplementedError on purpose.
- `cli.py` — argparse subcommands; thin shell over the library so the
  future FastAPI layer reuses the same functions.
- `tests/test_eligible.py` — tests encode product lessons (FTTP unclear,
  DRW/Bain ineligible for 2030, taxonomy behavior), not just mechanics.

## Try breaking it (good first exercises)
1. Add a catalog row with `citizenship_required` and watch the verdict.
2. Change profile graduation_year to 2029; DRW flips, FTTP stays unclear.
3. Write a test for a posting that says "must be authorized to work".
