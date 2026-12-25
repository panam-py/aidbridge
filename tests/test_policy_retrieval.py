import pytest
from sqlalchemy import select

from app.models.policy import Policy, PolicyChunk
from app.services.policy_retrieval import PolicyRetrievalService

class FakeEmbeddingProvider:
    async def generate_embedding(self, text, task_type):
        assert task_type == "RETRIEVAL_QUERY"

        # The query points entirely in the first vector dimention
        return [1.0] + [0.0] * 767


@pytest.mark.asyncio
async def test_retrieve_relevant_chunks(db_session, monkeypatch):
    monkeypatch.setattr("app.services.policy_retrieval.GeminiEmbeddingProvider", FakeEmbeddingProvider)

    # Create three policies
    best_match = Policy(
        policy_code="TEST-001",
        title="Temporary Household Assistance",
        version="1.0",
        assistance_type="temporary_household_support",
        jurisdiction="Nigeria",
        content="Temporary assistance policy.",
        is_active=True,
    )

    weaker_match = Policy(
        policy_code="TEST-002",
        title="Education Assistance",
        version="1.0",
        assistance_type="education_support",
        jurisdiction="Nigeria",
        content="Education assistance policy.",
        is_active=True,
    )

    inactive_match = Policy(
        policy_code="TEST-003",
        title="Inactive Assistance",
        version="1.0",
        assistance_type="temporary_household_support",
        jurisdiction="Nigeria",
        content="Inactive policy.",
        is_active=False,
    )

    db_session.add_all([best_match, weaker_match , inactive_match])
    await db_session.flush()

    # Give each policy chunk a predictable embedding
    db_session.add_all([
        PolicyChunk(
            policy_id=best_match.id,
            chunk_index=0,
            content="Household income must be below NGN 100,000.",
            embedding=[1.0] + [0.0] * 767,
        ),
        PolicyChunk(
            policy_id=weaker_match.id,
            chunk_index=0,
            content="Applicants must meet education requirements.",
            embedding=[0.0, 1.0] + [0.0] * 766,
        ),
        PolicyChunk(
            policy_id=inactive_match.id,
            chunk_index=0,
            content="This policy is inactive.",
            embedding=[1.0] + [0.0] * 767,
        ),
    ])

    await db_session.commit()

    results = await PolicyRetrievalService.retrieve_relevant_chunks(db_session, query="Application household income")

    assert len(results) == 2

    # Most similar policy should come first
    assert results[0].policy_code == "TEST-001"
    assert results[0].similarity_score == pytest.approx(1.0)

    assert results[1].policy_code == "TEST-002"
    assert results[1].similarity_score == pytest.approx(0.0)

    # Inactive policies must never be returned
    assert all(result.policy_code != "TEST-003" for result in results)