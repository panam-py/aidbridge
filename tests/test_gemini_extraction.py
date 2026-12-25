import asyncio

from app.services.applicant_extraction import extract_applicant_info

def test_extract_applicant_info():
    document_text = """
    Applicant Name: John Doe
    Household Size: 4
    Monthly Household Income: NGN 85000
    Employment Status: Unemployed
    """

    result = asyncio.run(extract_applicant_info(document_text))

    print(result)

    assert result.applicant_name == "John Doe"
    assert result.household_size == 4
    assert result.monthly_household_income == 85000
    assert result.employment_status == "unemployed"
