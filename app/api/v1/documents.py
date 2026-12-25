from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.services.document_extraction import (
    DocumentExtractionError,
    extract_text_from_pdf
)

from app.services.applicant_extraction import extract_applicant_info, ApplicantExtractionError
from app.services.llm.gemini import LLMProviderError

router = APIRouter(prefix="/documents", tags=["Documents"])

MAX_FILE_SIZE = 10 * 1024 * 1024 #10 MB

@router.post("/extract")
async def extract_documents(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Only PDF documents are supported."
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="File exceeds the 10MB size limit."
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            details="Invalid PDF file"
        )

    try:
        extracted_text = extract_text_from_pdf(content)
        applicant_info = await extract_applicant_info(extracted_text)
    except DocumentExtractionError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)) from exc
    except LLMProviderError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Applicant information extraction failed.") from exc
    except ApplicantExtractionError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="AI evidence that could not be verified") from exc
    return {
        "filename": file.filename,
        "extracted_text": extracted_text,
        "applicant_info": applicant_info.model_dump()
    }