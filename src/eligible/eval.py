"""Golden-set evaluation harness (Week 2 fills in extraction scoring)."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

GOLDEN = (Path(__file__).resolve().parents[2]
          / "tests" / "fixtures" / "golden.json")


def load_golden(path: Path | str = GOLDEN) -> dict:
    return json.loads(Path(path).read_text())


def verdict_distribution(golden: dict) -> Counter:
    return Counter(e["expected_verdict_for_profile"]
                   for e in golden["entries"])


def score_verdicts(predicted: dict[str, str], golden: dict) -> dict:
    """predicted: entry id -> verdict. Returns accuracy + false-eligible."""
    entries = golden["entries"]
    correct = sum(1 for e in entries
                  if predicted.get(e["id"]) == e["expected_verdict_for_profile"])
    false_eligible = sum(
        1 for e in entries
        if predicted.get(e["id"]) == "eligible"
        and e["expected_verdict_for_profile"] != "eligible")
    return {"n": len(entries), "accuracy": correct / len(entries),
            "false_eligible": false_eligible}


def _expected_authorization(entry: dict) -> str:
    flag = entry["fields"].get("authorization", "not_stated")
    if flag in {"cpt_required", "no_cpt_educational", "not_stated",
                "unclear", "citizenship_required"}:
        return flag
    return "unclear"  # free-text language is never settled


def _golden_text(entry: dict) -> str:
    """Evidence-snippet text for extraction scoring.

    This is deliberately not a full-posting score: golden entries store
    verified evidence quotes, not complete posting bodies. It measures
    whether extraction + taxonomy recover the labeled authorization flag
    from the decisive language.
    """
    evidence = entry.get("evidence", {})
    parts = [entry["organization"], entry["program"],
             evidence.get("eligibility", ""),
             evidence.get("authorization", ""),
             evidence.get("notes", "")]
    return "\n".join(p for p in parts if p)


def score_authorization_extraction(golden: dict, extractor) -> dict:
    """Score an extractor callable(text)->ExtractedPosting on auth flags."""
    from .rules import classify_authorization_language

    rows = []
    for entry in golden["entries"]:
        try:
            result = extractor(_golden_text(entry))
            language = result.authorization_language.value
            predicted = (classify_authorization_language(language)[0]
                         if language else "not_stated")
        except Exception as exc:  # one bad response must not kill the run
            language = f"ERROR: {exc}"
            predicted = "error"
        expected = _expected_authorization(entry)
        rows.append({"id": entry["id"], "expected": expected,
                     "predicted": predicted, "language": language,
                     "correct": predicted == expected})
    correct = sum(r["correct"] for r in rows)
    false_cpt = sum(1 for r in rows
                    if r["predicted"] == "cpt_required"
                    and r["expected"] != "cpt_required")
    return {"n": len(rows), "accuracy": correct / len(rows),
            "false_cpt": false_cpt, "rows": rows}
