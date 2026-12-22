from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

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

    model_config = ConfigDict(from_attributes=True)

    