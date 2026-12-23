import pytest

from app.services.document_extraction import (
    DocumentExtractionError,
    extract_text_from_pdf
)

def test_extract_text_from_valid_pdf(monkeypatch):
    class FakePage:
        def extract_text(self):
            return "Applicant: John Doe"

    class FakePdfReader:
        def __init__(self, file):
            self.is_encrypted = False
            self.pages = [FakePage()]

    monkeypatch.setattr(
        "app.services.document_extraction.PdfReader",
        FakePdfReader,
    )

    result = extract_text_from_pdf(b"fake pdf content")

    assert result == "Applicant: John Doe"

def test_extract_text_from_empty_pdf(monkeypatch):
    class FakePage:
        def extract_text(self):
            return None

    class FakePdfReader:
        def __init__(self, file):
            self.is_encrypted = False
            self.pages = [FakePage()]

    monkeypatch.setattr("app.services.document_extraction.PdfReader", FakePdfReader)

    with pytest.raises(DocumentExtractionError):
        extract_text_from_pdf(b"Fake pdf content")

def test_extract_text_from_invalid_pdf(monkeypatch):
    class FakePdfReader:
        def __init__(self, file):
            raise ValueError("Invalid PDF")

    monkeypatch.setattr("app.services.document_extraction.PdfReader", FakePdfReader)

    with pytest.raises(DocumentExtractionError):
        extract_text_from_pdf(b"invalid content")