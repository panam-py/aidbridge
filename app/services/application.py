import uuid

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.application import Application
from app.schemas.application import ApplicationCreate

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