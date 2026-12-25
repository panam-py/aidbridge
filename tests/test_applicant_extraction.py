
import pytest
from unittest.mock import AsyncMock, MagicMock

from app.schemas.extracted import (
    ExtractedApplicantInfo,
    FieldEvidence,
)
from app.services.applicant_extraction import (
    ApplicantExtractionError,
    extract_applicant_info,
    validate_field_value,
)


DOCUMENT = """
Applicant name: Ada Nwosu
Household size: 4 people
Monthly household income: NGN 85,000
Employment status: Self-employed
"""


def make_extracted_info(
    *,
    name="Ada Nwosu",
    household_size=4,
    income=85000,
    currency="NGN",
    employment="self_employed",
    evidence=None,
):
    if evidence is None:
        evidence = [
            FieldEvidence(
                field_name="applicant_name",
                quoted_text="Applicant name: Ada Nwosu",
            ),
            FieldEvidence(
                field_name="household_size",
                quoted_text="Household size: 4 people",
            ),
            FieldEvidence(
                field_name="monthly_household_income",
                quoted_text="Monthly household income: NGN 85,000",
            ),
            FieldEvidence(
                field_name="income_currency",
                quoted_text="Monthly household income: NGN 85,000",
            ),
            FieldEvidence(
                field_name="employment_status",
                quoted_text="Employment status: Self-employed",
            ),
        ]

    return ExtractedApplicantInfo(
        applicant_name=name,
        household_size=household_size,
        monthly_household_income=income,
        income_currency=currency,
        employment_status=employment,
        evidence=evidence,
    )


@pytest.mark.parametrize(
    "field,value,quote",
    [
        ("applicant_name", "Ada Nwosu", "Applicant name: Ada Nwosu"),
        ("household_size", 4, "Household size: 4 people"),
        ("monthly_household_income", 85000, "Income: NGN 85,000"),
        ("income_currency", "NGN", "Income: NGN 85,000"),
        ("employment_status", "self_employed", "Self-employed"),
    ],
)
def test_valid_field_evidence(field, value, quote):
    assert validate_field_value(field, value, quote)


@pytest.mark.parametrize(
    "field,value,quote",
    [
        ("applicant_name", "John Doe", "Applicant name: Ada Nwosu"),
        ("household_size", 5, "Household size: 4 people"),
        ("monthly_household_income", 95000, "Income: NGN 85,000"),
        ("income_currency", "USD", "Income: NGN 85,000"),
        ("employment_status", "unemployed", "Self-employed"),
    ],
)
def test_invalid_field_evidence(field, value, quote):
    assert not validate_field_value(field, value, quote)


@pytest.mark.asyncio
async def test_extract_applicant_info_success(monkeypatch):
    provider = MagicMock()
    provider.generate_structured = AsyncMock(
        return_value=make_extracted_info()
    )

    monkeypatch.setattr(
        "app.services.applicant_extraction.GeminiProvider",
        lambda: provider,
    )

    result = await extract_applicant_info(DOCUMENT)

    assert result.applicant_name == "Ada Nwosu"
    assert result.household_size == 4
    assert result.monthly_household_income == 85000
    assert result.income_currency == "NGN"
    assert result.employment_status == "self_employed"

    provider.generate_structured.assert_awaited_once()


@pytest.mark.asyncio
async def test_rejects_evidence_not_found_in_document(monkeypatch):
    info = make_extracted_info(
        evidence=[
            FieldEvidence(
                field_name="applicant_name",
                quoted_text="Applicant name: John Doe",
            )
        ]
    )

    provider = MagicMock()
    provider.generate_structured = AsyncMock(return_value=info)

    monkeypatch.setattr(
        "app.services.applicant_extraction.GeminiProvider",
        lambda: provider,
    )

    with pytest.raises(
        ApplicantExtractionError,
        match="could not be verified",
    ):
        await extract_applicant_info(DOCUMENT)


@pytest.mark.asyncio
async def test_rejects_value_not_supported_by_quote(monkeypatch):
    info = make_extracted_info(income=95000)

    provider = MagicMock()
    provider.generate_structured = AsyncMock(return_value=info)

    monkeypatch.setattr(
        "app.services.applicant_extraction.GeminiProvider",
        lambda: provider,
    )

    with pytest.raises(
        ApplicantExtractionError,
        match="does not support the extracted value",
    ):
        await extract_applicant_info(DOCUMENT)


@pytest.mark.asyncio
async def test_rejects_extracted_field_without_evidence(monkeypatch):
    info = make_extracted_info(
        evidence=[
            FieldEvidence(
                field_name="applicant_name",
                quoted_text="Applicant name: Ada Nwosu",
            )
        ]
    )

    provider = MagicMock()
    provider.generate_structured = AsyncMock(return_value=info)

    monkeypatch.setattr(
        "app.services.applicant_extraction.GeminiProvider",
        lambda: provider,
    )

    with pytest.raises(
        ApplicantExtractionError,
        match="No evidence was provided",
    ):
        await extract_applicant_info(DOCUMENT)
