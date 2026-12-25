import asyncio

from app.db.session import AsyncSessionLocal
from app.schemas.policy import PolicyCreate
from app.services.policy_ingestion import PolicyIngestionService


async def main():
    policy = PolicyCreate(
        policy_code="THA-001",
        title="Temporary Household Assistance Programme",
        version="1.0",
        assistance_type="Temporary household support",
        jurisdiction="Nigeria",
        content="""Temporary Household Assistance Policy

Purpose:
This programme provides temporary financial assistance to
households experiencing financial hardship.

Eligibility criteria:
1. The applicant must reside within Nigeria.
2. The household must contain at least one member.
3. Combined monthly household income must not exceed NGN 100,000.
4. Applicants may be employed, unemployed, self-employed,
   students, retired, or other.
5. Applicants must provide sufficient information to establish
   household size and monthly household income.

Assessment guidance:
Compare monthly household income against NGN 100,000.
Verify household size from submitted information.
If information is missing, request additional information.
Do not infer missing information.
Final approval decisions must be made by a human caseworker.

This is a fictional policy for software demonstration only.
"""
    )

    async with AsyncSessionLocal() as db:
        result = await PolicyIngestionService.ingest_policy(db, policy)
        print(f"Successfully ingested: {result.policy_code}")


if __name__ == "__main__":
    asyncio.run(main())