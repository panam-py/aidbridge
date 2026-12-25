from typing import Literal
from pydantic import BaseModel, Field


class PolicyEvidence(BaseModel):
    policy_code: str
    policy_version: str
    quoted_text: str


class CriterionAssessment(BaseModel):
    criterion: str
    finding: Literal["supported", "contradicted", "insufficient_information"]
    explanation: str
    evidence: list[PolicyEvidence] = Field(default_factory=list)

class ApplicantAssessment(BaseModel):
    summary: str
    criteria_assessments: list[CriterionAssessment]
    missing_information: list[str] = Field(default_factory=list)
