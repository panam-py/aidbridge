from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.application import Application
from app.schemas.application import (
    ApplicationCreate,
    ApplicationResponse,
)
from app.services.application import ApplicationService

router = APIRouter(
    prefix="/applications",
    tags=["Applications"],
)

@router.post("/", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
async def create_application(data: ApplicationCreate, db: AsyncSession = Depends(get_db)):
    return await ApplicationService.create_application(db, data)

@router.get("/{app_id}", response_model=ApplicationResponse)
async def get_application(app_id: UUID, db: AsyncSession = Depends(get_db)):
    app = await ApplicationService.get_application(db, app_id)
    
    if app is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )

    return app