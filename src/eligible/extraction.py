"""LLM extraction contract.

Week 2 task: implement extract_posting() with structured LLM output.
Every field must carry the evidence quote it came from and a confidence;
missing fields are None ("not stated"), never guessed. Low-confidence
fields surface for user correction and become eval cases.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ExtractedField:
    value: str | None
    evidence: str  # exact quote from the posting, "" if not stated
    confidence: float  # 0..1


@dataclass(frozen=True)
class ExtractedPosting:
    organization: ExtractedField
    program: ExtractedField
    deadline: ExtractedField
    graduation_window: ExtractedField
    class_years: ExtractedField
    authorization_language: ExtractedField
    location: ExtractedField


EXTRACTION_PROMPT = """Extract these fields from the posting as JSON.
For each field return {"value": ..., "evidence": "<exact quote>",
"confidence": 0..1}. If a field is not stated, value=null, evidence="",
confidence=1.0. Never infer eligibility that is not written.
Fields: organization, program, deadline, graduation_window, class_years,
authorization_language, location."""


def extract_posting(text: str) -> ExtractedPosting:
    raise NotImplementedError(
        "Week 2: wire an LLM structured-output call using EXTRACTION_PROMPT, "
        "then evaluate against the golden set in tests/fixtures/.")
