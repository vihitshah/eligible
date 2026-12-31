"""Posting extraction: baseline regex extractor + LLM response contract.

Week 2 design:
1. `extract_baseline` — deterministic regex extractor. No API key, fully
   testable, and the bar the LLM version must beat on the golden set.
2. `parse_llm_response` — validates structured LLM JSON against the
   contract: every field needs value/evidence/confidence, evidence must
   be an exact substring of the posting, missing = null + empty evidence.
   Hallucinated evidence is rejected, not trusted.
3. `extract_with_llm` — provider-agnostic: pass any callable that takes
   (prompt, text) and returns a JSON string (Anthropic, OpenAI, local).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Callable

FIELDS = ("organization", "program", "deadline", "graduation_window",
          "class_years", "authorization_language", "location")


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


def _missing() -> ExtractedField:
    return ExtractedField(None, "", 1.0)


def _find(pattern: str, text: str, confidence: float = 0.9) -> ExtractedField:
    m = re.search(pattern, text, re.I)
    if not m:
        return _missing()
    evidence = m.group(0).strip()
    return ExtractedField(evidence, evidence, confidence)


def _authorization(text: str) -> ExtractedField:
    """Pick the most decisive authorization sentence, not merely first.

    Preference Model says "authorized to work" before "F-1 students on
    CPT are welcome"; first-match extraction loses the CPT signal.
    """
    protected = text.replace("U.S.", "U<dot>S<dot>")
    sentences = [s.strip().replace("<dot>", ".")
                 for s in re.split(r"(?<=[.!?])\s+|\n+", protected)
                 if s.strip()]
    patterns = [
        r"u\.?s\.? citizens?|green card|permanent residents?|"
        r"security clearance|u\.?s\.? persons?|itar|export.control|"
        r"do not offer.*(?:cpt|opt)",
        r"\bcpt\b|curricular practical training",
        r"do(?:es)? not sponsor|will not sponsor|require sponsorship|"
        r"authorized to work|permanent work authorization",
    ]
    for pattern in patterns:
        for sentence in sentences:
            if re.search(pattern, sentence, re.I):
                return ExtractedField(sentence, sentence, 0.9)
    return _missing()


def extract_baseline(text: str) -> ExtractedPosting:
    """Regex baseline. Organization/program/location are left to the LLM
    or user input; the eligibility-critical fields are extracted here."""
    return ExtractedPosting(
        organization=_missing(),
        program=_missing(),
        deadline=_find(
            r"(?:deadline|apply by|applications? close)[^.\n]*?"
            r"(?:january|february|march|april|may|june|july|august|"
            r"september|october|november|december)\s+\d{1,2},?\s+\d{4}",
            text),
        graduation_window=_find(
            r"graduat\w*[^.\n]*(?:dec(?:ember)?|jun(?:e)?)\s+\d{4}"
            r"(?:\s*[-–]\s*(?:dec(?:ember)?|jun(?:e)?)\s+\d{4}|\s+or later)?",
            text),
        class_years=_find(
            # Class year needs student context: bare "first year" also
            # matches marketing copy ("grows revenue in their first year",
            # Ramp posting, 2026-12-31) — a false positive we caught live.
            r"(?:first|second|third|fourth)[- ]year\s+"
            r"(?:students?|undergraduates?|undergrads?)|"
            r"freshm[ae]n|sophomores?|juniors?|seniors?\s+students?",
            text, confidence=0.8),
        authorization_language=_authorization(text),
        location=_missing(),
    )


def _loads_llm_json(raw: str) -> dict:
    """Parse LLM JSON, tolerating fences/prose and trailing commas."""
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start >= 0 and end > start:
        text = text[start:end + 1]
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        repaired = re.sub(r",\s*([}\]])", r"\1", text)
        return json.loads(repaired)


def parse_llm_response(raw: str, source_text: str) -> ExtractedPosting:
    """Validate LLM JSON. Raises ValueError on contract violations,
    including evidence that is not an exact quote from the posting."""
    data = _loads_llm_json(raw)
    fields: dict[str, ExtractedField] = {}
    for name in FIELDS:
        if name not in data:
            raise ValueError(f"missing field: {name}")
        item = data[name]
        value, evidence = item.get("value"), item.get("evidence", "")
        confidence = float(item.get("confidence", 0.0))
        if not 0.0 <= confidence <= 1.0:
            raise ValueError(f"{name}: confidence out of range")
        if value is None:
            if evidence:
                raise ValueError(f"{name}: null value with evidence")
        elif evidence not in source_text:
            raise ValueError(f"{name}: evidence is not an exact quote")
        fields[name] = ExtractedField(value, evidence, confidence)
    return ExtractedPosting(**fields)


def extract_with_llm(
    text: str, llm: Callable[[str, str], str]
) -> ExtractedPosting:
    """llm(prompt, text) -> JSON string. Provider wiring is the caller's
    job, so tests can pass a fake and no API key lives in this module."""
    prompt = EXTRACTION_PROMPT
    for attempt in range(3):
        try:
            return parse_llm_response(llm(prompt, text), text)
        except (json.JSONDecodeError, ValueError) as exc:
            if attempt == 2:
                raise
            prompt = (
                EXTRACTION_PROMPT
                + f"\nYour previous response was invalid ({exc}). "
                  "Return one valid JSON object only: double-quoted keys, "
                  "no trailing commas, no markdown fences. Null values "
                  "must have empty evidence.")
