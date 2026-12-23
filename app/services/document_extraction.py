from io import BytesIO

from pypdf import PdfReader

class DocumentExtractionError(Exception):
    pass

def extract_text_from_pdf(file_content: bytes) -> str:
    try:
        pdf = PdfReader(BytesIO(file_content))

        if pdf.is_encrypted:
            raise DocumentExtractionError("Encrypted PDFs are not supported")

        extracted_pages = []

        for page in pdf.pages:
            text = page.extract_text() or ""
            extracted_pages.append(text)

        extracted_text = "\n".join(extracted_pages).strip()

        if not extracted_text:
            raise DocumentExtractionError("No readable text found in the PDF.")

        return extracted_text
    except DocumentExtractionError:
        raise
    except Exception as exc:
        raise DocumentExtractionError("Could not read the PDF") from exc