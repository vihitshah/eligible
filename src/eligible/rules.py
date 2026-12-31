"""Deterministic eligibility rules.

The LLM extracts fields with evidence; this module decides. Authorization
language that is absent or ambiguous yields UNCLEAR, never a guessed yes.
"""
from __future__ import annotations

import re

from .models import Opportunity, StudentProfile, Verdict, VerdictStatus

# Work-authorization language taxonomy: phrase pattern -> interpretation.
AUTHORIZATION_TAXONOMY: list[tuple[str, str, str]] = [
    # Hard stops first: these override any generic sponsorship/CPT wording.
    (r"u\.?s\.? citizens?|green card|permanent residents?|"
     r"permanent work authorization|security clearance|"
     r"u\.?s\.? persons?|itar|export.control|"
     r"(?:do not|does not|will not|unable to|no) (?:offer |provide )?"
     r"(?:visa sponsorship,? )?(?:cpt|opt)|"
     r"unable to provide employment sponsorship to students on f-1",
     "citizenship_required", "Hard ineligible for F-1 students."),
    (r"(?:will you|do you|asks whether).{0,80}(?:require|need).{0,40}(?:cpt|opt|sponsorship)",
     "unclear", "Application disclosure question; no policy stated."),
    # Explicit CPT acceptance settles the employer side even when the same
    # posting says it will not sponsor a new visa.
    (r"f-1 students? on cpt|accept(?:s|ed)? cpt|"
     r"international students?.{0,80}cpt|"
     r"(?:join|eligible|approved).{0,40}(?:with|for) cpt|"
     r"need to obtain a ['\"]?cpt",
     "cpt_required", "Employer/program explicitly accepts CPT; "
                     "confirm authorization with DSO."),
    (r"will not sponsor|do not sponsor|no sponsorship|"
     r"ineligible for visa sponsorship",
     "unclear", "Often means no H-1B sponsorship; CPT is authorized by the "
                "university, but some employers mean no CPT either. Ask."),
    (r"authorized to work in the (us|united states)",
     "unclear", "CPT may satisfy this for the internship itself. Confirm."),
    (r"now or in the future require sponsorship|"
     r"need sponsorship at any point in the future",
     "unclear", "Answer depends on role and plans; disclose F-1/CPT to the "
                "recruiter instead of auto-answering."),
    (r"cpt|curricular practical training",
     "cpt_required", "CPT authorization required; confirm with DSO."),
]

_GRAD_RANGE = re.compile(
    r"graduat\w* (?:dec|december) (\d{4})[-–]?(?:jun|june) (\d{4})", re.I)
_GRAD_OR_LATER = re.compile(
    r"graduating (?:dec|december) (\d{4}) or later", re.I)
_EXCLUDES = re.compile(r"excludes (?:jun|june) (\d{4})", re.I)


def classify_authorization_language(text: str) -> tuple[str, str]:
    """Return (authorization_flag, explanation) for posting text."""
    lowered = text.lower()
    for pattern, flag, explanation in AUTHORIZATION_TAXONOMY:
        if re.search(pattern, lowered):
            return flag, explanation
    return "not_stated", "No work-authorization language found."


def _graduation_ok(profile: StudentProfile, eligibility: str) -> bool | None:
    """True/False if the catalog text settles it, None if unstated."""
    m = _EXCLUDES.search(eligibility)
    if m and profile.graduation_year == int(m.group(1)):
        return False
    m = _GRAD_RANGE.search(eligibility)
    if m:
        lo, hi = int(m.group(1)), int(m.group(2))
        return lo <= profile.graduation_year <= hi
    m = _GRAD_OR_LATER.search(eligibility)
    if m:
        return profile.graduation_year >= int(m.group(1))
    return None


def evaluate(profile: StudentProfile, opp: Opportunity) -> Verdict:
    reasons: list[str] = []
    questions: list[str] = []

    if opp.status in {"closed", "no_current_posting", "no_2027_posting",
                      "unverified"}:
        return Verdict(opp, VerdictStatus.INELIGIBLE,
                       (f"Catalog status is {opp.status}; not open to apply.",))
    if opp.status == "watch":
        reasons.append("Not yet open; watch for the application window.")

    grad_ok = _graduation_ok(profile, opp.eligibility)
    if grad_ok is False:
        return Verdict(opp, VerdictStatus.INELIGIBLE,
                       (f"Graduation window excludes class of "
                        f"{profile.graduation_year}: {opp.eligibility}",))
    if grad_ok is True:
        reasons.append("Graduation window includes your class year.")

    if "sophomore" in opp.eligibility.lower() and \
            "first" not in opp.eligibility.lower() and \
            profile.class_year == "freshman":
        return Verdict(opp, VerdictStatus.INELIGIBLE,
                       ("Sophomore-only program.",))

    if opp.authorization == "citizenship_required":
        return Verdict(opp, VerdictStatus.INELIGIBLE,
                       ("Requires citizenship/permanent authorization.",))
    if opp.authorization not in {"cpt_required", "no_cpt_educational"}:
        # Covers not_stated, unclear, unverified, and free-text language
        # like GSoC's "eligible to work in country of residence".
        questions.append(
            "Work authorization is not settled "
            f"({opp.authorization}): ask the organizer whether F-1 "
            "students may participate and whether CPT is required, "
            "and confirm with your DSO.")
    if opp.authorization == "cpt_required":
        reasons.append(
            "Employer/program accepts the CPT path; eligible conditional "
            "on DSO authorization, timing, and course enrollment.")
    elif opp.type == "internship" and profile.visa == "F-1":
        questions.append(
            "Internship on F-1 generally needs CPT authorization before "
            "starting; confirm timing and course enrollment with your DSO.")

    if questions:
        return Verdict(opp, VerdictStatus.UNCLEAR, tuple(reasons),
                       tuple(questions))
    return Verdict(opp, VerdictStatus.ELIGIBLE, tuple(reasons))
