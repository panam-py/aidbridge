from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.application import ApplicationStatus
from app.schemas.application import (
    ApplicationCreate,
    ApplicationResponse,
)
from app.services.application import ApplicationService
from app.services.document_extraction import DocumentExtractionError, extract_text_from_pdf
from app.services.applicant_extraction import extract_applicant_info, ApplicantExtractionError
from app.services.applicant_assessment import ApplicantAssessmentService, AssessmentError
from app.services.llm.gemini import LLMProviderError
from app.services.llm.embeddings import EmbeddingProviderError
from app.schemas.application import ApplicationDecision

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

@router.post("/{app_id}/assess")
async def assess_application(app_id: UUID, file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    app = await ApplicationService.get_application(db, app_id)

    if app is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    if app.status in {ApplicationStatus.APPROVED, ApplicationStatus.REJECTED}:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="This application has already received  decision.")

    if file.content_type != "application/pdf":
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Only PDF documents are supported")

    content = await file.read(10 * 1024 * 1024 + 1)

    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=status.HTTP_413_CONTENT_TOO_LARGE, detail="File exceeds the 10MB size limit.")

    if not content.startswith(b"%PDF-"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalis PDF file.")

    try:
        extracted_text = extract_text_from_pdf(content)

        if not extracted_text.strip():
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="No readable text found in the PDF.")

        applicant_info = await extract_applicant_info(extracted_text)

        assessment = await ApplicantAssessmentService.assess_applicant(db, applicant_info, assistance_context=app.assistance_type)
        saved_app = await ApplicationService.save_assessment(db, app, file.filename or "uploaded.pdf", applicant_info, assessment)
    except DocumentExtractionError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)) from exc
    except ApplicantExtractionError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Applicant information extraction failed.") from exc
    except (LLMProviderError, EmbeddingProviderError) as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="AI processing failed. Please try again.") from exc
    except AssessmentError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)) from exc
    return {
        "application_id": str(saved_app.id),
        "reference": saved_app.reference,
        "status": saved_app.status.value,
        "extracted_application": saved_app.extracted_applicant,
        "assessment": saved_app.assessment
    }

@router.patch("/{app_id}/decision")
async def decide_application(app_id: UUID, data: ApplicationDecision, db: AsyncSession = Depends(get_db)):
    app = await ApplicationService.get_application(db, app_id)

    if app is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found.")
    
    try:
        decision = ApplicationStatus(data.decision)

        app = await ApplicationService.record_decision(db, app, decision, data.review_notes)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return {
        "application_id": str(app.id),
        "reference": app.reference,
        "status": app.status.value,
        "review_notes": app.review_notes,
        "reviewed_at": app.reviewed_at,
    }