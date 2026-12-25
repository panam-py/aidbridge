from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from typing import Literal

from app.models.application import ApplicationStatus

class ApplicationCreate(BaseModel):
    applicant_name: str = Field(min_length=2, max_length=150)
    applicant_email: EmailStr
    assistance_type: str = Field(min_length=10, max_length=5000)
    description: str = Field(min_length=10, max_length=5000)

class ApplicationResponse(BaseModel):
    id: UUID
    reference: str
    applicant_name: str
    applicant_email: EmailStr
    assistance_type: str
    description: str
    status: ApplicationStatus
    created_at: datetime
    updated_at: datetime
    document_filename: str | None = None
    extracted_applicant: dict | None = None
    assessment: dict | None = None
    review_notes: str | None = None
    reviewed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)

class ApplicationDecision(BaseModel):
    decision: Literal["approved", "rehected", "needs_information"]
    review_notes: str = Field(min_length=5, max_length=5000)

    