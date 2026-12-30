from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class OpportunityType(str, Enum):
    INTERNSHIP = "internship"
    EARLY_INSIGHT = "early_insight"
    OPEN_SOURCE = "open_source"
    FELLOWSHIP = "fellowship"
    RESEARCH = "research"


class Authorization(str, Enum):
    CPT_REQUIRED = "cpt_required"
    NO_CPT_EDUCATIONAL = "no_cpt_educational"
    NOT_STATED = "not_stated"
    UNCLEAR = "unclear"
    CITIZENSHIP_REQUIRED = "citizenship_required"


class VerdictStatus(str, Enum):
    ELIGIBLE = "eligible"
    INELIGIBLE = "ineligible"
    UNCLEAR = "unclear"


@dataclass(frozen=True)
class Opportunity:
    organization: str
    program: str
    type: str
    official_url: str
    status: str
    deadline: str
    eligibility: str
    authorization: str
    last_verified: str
    notes: str = ""

    @property
    def is_open(self) -> bool:
        return self.status.startswith("open")


@dataclass(frozen=True)
class StudentProfile:
    school: str
    major: str
    graduation_year: int
    graduation_month: int  # 1-12
    class_year: str  # freshman | sophomore | junior | senior
    visa: str  # e.g. "F-1"
    cpt_available_from: str = ""  # ISO date, "" if unknown
    skills: tuple[str, ...] = field(default_factory=tuple)
    projects: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class Verdict:
    opportunity: Opportunity
    status: VerdictStatus
    reasons: tuple[str, ...]
    questions_to_ask: tuple[str, ...] = ()
