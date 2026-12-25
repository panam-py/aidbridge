from typing import Literal

from pydantic import BaseModel, Field


EvidenceField = Literal[
    "applicant_name",
    "household_size",
    "monthly_household_income",
    "income_currency",
    "employment_status",
]
class FieldEvidence(BaseModel):
    field_name: EvidenceField
    quoted_text: str

class ExtractedApplicantInfo(BaseModel):
    applicant_name: str | None = Field(default=None, description="Applicant's full name as stated in the document.")
    household_size: int | None = Field(default=None, ge=1, description="Number of people in applicant's household.")
    monthly_household_income: float | None = Field(default=None, ge=0, description="Monthly household income as a numeric amount.")
    income_currency: str | None = Field(default=None, description="Currency explicitly stated for the income.")
    employment_status: Literal["employed", "unemployed", "self_employed", "student", "retired", "other"] | None = None
    evidence: list[FieldEvidence] = Field(default_factory=list, description="Direct quotations supporting extracted fields.")

