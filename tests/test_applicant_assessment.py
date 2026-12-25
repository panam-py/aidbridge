import pytest

from app.services.applicant_assessment import AssessmentError
from app.schemas.assessment import ApplicantAssessment, CriterionAssessment, PolicyEvidence
from app.schemas.extracted import ExtractedApplicantInfo
from app.services.applicant_assessment import ApplicantAssessmentService

@pytest.mark.asyncio
async def test_assess_applicant(monkeypatch):
    policy_text = ("Eligible household must have monthly income below NGN 100,000.")

    async def fake_retrieve_relevant_chunks(db, query, top_k=5):
        assert "monthly_household_income" in query
        return [
            type("RetrievedChunk", (), {"policy_code": "TEMP-001", "policy_title": "Temporary Household Assistance", "policy_version": "1.0", "jurisdiction": "Nigeria", "content": policy_text},)()
        ]

    class FakeGeminiProvider:
        async def generate_structured(self, prompt, response_schema):
            assert "NGN 100,000" in prompt

            return ApplicantAssessment(
                summary="The applicant meets the stated income criterion.",
                criteria_assessments=[
                    CriterionAssessment(
                        criterion="Monthly household income below NGN 100,000",
                        finding="supported",
                        explanation="The reported income is NGN 85,000.",
                        evidence=[
                            PolicyEvidence(
                                policy_code="TEMP-001",
                                policy_version="1.0",
                                quoted_text=policy_text
                            )
                        ]
                    )
                ],
                missing_information=[],
            )
    
    monkeypatch.setattr("app.services.applicant_assessment.PolicyRetrievalService.retrieve_relevant_chunks", fake_retrieve_relevant_chunks)
    monkeypatch.setattr("app.services.applicant_assessment.GeminiProvider", FakeGeminiProvider)

    applicant = ExtractedApplicantInfo(
        applicant_name="Amara Okafor",
        household_size=4,
        monthly_household_income=85000,
        income_currency="NGN",
        employment_status="unemployed"
    )

    assessment = await ApplicantAssessmentService.assess_applicant(
        db=None, applicant=applicant
    )

    assert assessment.criteria_assessments[0].finding == "supported"
    assert assessment.criteria_assessments[0].evidence[0].policy_code == "TEMP-001"

@pytest.mark.asyncio
async def test_assessment_rejects_fabricated_evidence(monkeypatch):

    async def fake_retrieve_relevant_chunks(db, query, top_k=5):
        return [
            type(
                "RetrievedChunk",
                (),
                {
                    "policy_code": "TEMP-001",
                    "policy_title": "Temporary Assistance",
                    "policy_version": "1.0",
                    "jurisdiction": "Nigeria",
                    "content": "Eligible households must have monthly income below NGN 100,000.",
                },
            )()
        ]

    class FakeGeminiProvider:
        async def generate_structured(self, prompt, response_schema):
            return ApplicantAssessment(
                summary="The applicant meets the income criterion.",
                criteria_assessments=[
                    CriterionAssessment(
                        criterion="Monthly household income",
                        finding="supported",
                        explanation="The applicant qualifies.",
                        evidence=[
                            PolicyEvidence(
                                policy_code="TEMP-001",
                                policy_version="1.0",
                                quoted_text="All applicants must earn below NGN 200,000.",
                            )
                        ],
                    )
                ],
            )

    monkeypatch.setattr(
        "app.services.applicant_assessment.PolicyRetrievalService.retrieve_relevant_chunks",
        fake_retrieve_relevant_chunks,
    )
    monkeypatch.setattr(
        "app.services.applicant_assessment.GeminiProvider",
        FakeGeminiProvider,
    )

    applicant = ExtractedApplicantInfo(
        applicant_name="Amara Okafor",
        household_size=4,
        monthly_household_income=85000,
        income_currency="NGN",
        employment_status="unemployed",
    )


    with pytest.raises(AssessmentError, match="Assessment contains evidence not found in the retrieved policy."):
        await ApplicantAssessmentService.assess_applicant(
            db=None,
            applicant=applicant,
        )

@pytest.mark.asyncio
async def test_assessment_fails_when_no_policies_are_found(monkeypatch):

    async def fake_retrieve_relevant_chunks(db, query, top_k=5):
        return []

    monkeypatch.setattr(
        "app.services.applicant_assessment.PolicyRetrievalService.retrieve_relevant_chunks",
        fake_retrieve_relevant_chunks,
    )

    applicant = ExtractedApplicantInfo(
        applicant_name="Amara Okafor",
        household_size=4,
        monthly_household_income=85000,
        income_currency="NGN",
        employment_status="unemployed",
    )

    from app.services.applicant_assessment import AssessmentError

    with pytest.raises(
        AssessmentError,
        match="No relevant active policies were found for this applicant.",
    ):
        await ApplicantAssessmentService.assess_applicant(
            db=None,
            applicant=applicant,
        )