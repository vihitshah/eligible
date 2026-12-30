# Eligible (working name)

Eligibility-first opportunity copilot for F-1 freshmen/sophomores: a verified
catalog of internships and educational/early-insight programs with direct
official links, plus eligible / ineligible / unclear verdicts with evidence.

## Quick start (no dependencies, Python 3.10+)

```bash
cd eligible
PYTHONPATH=src python3 -m eligible.cli list --status open
PYTHONPATH=src python3 -m eligible.cli list --type early_insight
PYTHONPATH=src python3 -m eligible.cli deadlines
PYTHONPATH=src python3 -m eligible.cli check examples/profile.json
python3 -m unittest discover -s tests -v
```

## Layout
- `data/catalog.csv` — verified catalog (official links, deadlines, eligibility, authorization flags, last-verified dates)
- `src/eligible/models.py` — Opportunity, StudentProfile, Verdict
- `src/eligible/catalog.py` — CSV loader + filters
- `src/eligible/rules.py` — deterministic eligibility engine + authorization-language taxonomy
- `src/eligible/deadlines.py` — deadline priority queue (heap)
- `src/eligible/extraction.py` — LLM extraction contract (evidence spans) + stub
- `src/eligible/cli.py` — command-line interface
- `docs/SPEC.md` — full product spec and 10-week roadmap
- `tests/` — unit tests over the real catalog

## Principles
- Deterministic rules decide; AI extracts and explains.
- Every catalog entry is verified against the official page, with a last-verified date.
- Authorization `not_stated` is never silently upgraded to "no CPT needed."
- No auto-submit, no LinkedIn scraping, no legal advice — confirm CPT with your DSO.
