import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone

from app.models.application import Application, ApplicationStatus
from app.schemas.application import ApplicationCreate
from app.schemas.assessment import ApplicantAssessment
from app.schemas.extracted import ExtractedApplicantInfo

class ApplicationService:
    @staticmethod
    async def create_application(db: AsyncSession, data: ApplicationCreate) -> Application:
        app = Application(
            id=uuid.uuid4(),
            reference=f"ADB-{uuid.uuid4().hex[:10].upper()}",
            applicant_name=data.applicant_name,
            applicant_email=str(data.applicant_email),
            assistance_type=data.assistance_type,
            description=data.description,
        )

        db.add(app)

        await db.commit()
        await db.refresh(app)

        return app

    @staticmethod
    async def get_application(db: AsyncSession, app_id: uuid.UUID) -> Application | None:
        result = await db.execute(
            select(Application).where(Application.id == app_id)
        )

        app = result.scalar_one_or_none()

        return app

    @staticmethod
    async def save_assessment(db: AsyncSession, app: Application, filename: str, extracted: ExtractedApplicantInfo, assessment: ApplicantAssessment) -> Application:
        app.document_filename = filename
        app.extracted_applicant = extracted.model_dump(mode="json")
        app.assessment = assessment.model_dump(mode="json")
        app.status = ApplicationStatus.UNDER_REVIEW

        await db.commit()
        await db.refresh(app)

        return app

    @staticmethod
    async def record_decision(db: AsyncSession, app: Application, decision: ApplicationStatus, review_notes: str) -> Application:
        if app.assessment is None:
            raise ValueError("Application has not been assessed.")

        if app.status not in {ApplicationStatus.UNDER_REVIEW, ApplicationStatus.NEEDS_INFORMATION}:
            raise ValueError("Application cannot recieve another decision.")

        app.status = decision
        app.review_notes = review_notes
        app.reviewed_at = str(datetime.now(timezone.utc))

        await db.commit()
        await db.refresh(app)

        return app

