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
