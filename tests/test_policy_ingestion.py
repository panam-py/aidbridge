import pytest
from sqlalchemy import select
from unittest.mock import patch

from app.models.policy import Policy, PolicyChunk
from app.schemas.policy import PolicyCreate
from app.services.policy_ingestion import PolicyIngestionService
from app.services.llm.embeddings import EmbeddingProviderError

class FakeEmbeddingProvider:
    async def generate_embedding(self, text, task_type):
        assert task_type == "RETRIEVAL_DOCUMENT"

        # Return a predicatble 768-dimensional vector
        return [float(len(text))] * 768

@pytest.mark.asyncio
async def test_ingestion_policy(db_session, monkeypatch):
    monkeypatch.setattr(
        "app.services.policy_ingestion.GeminiEmbeddingProvider",
        FakeEmbeddingProvider
    )

    policy_content = (
        "Applicants must meet the household income requirement. "
        "Eligible households must have monthly income below NGN 100,000. "
    ) * 40

    data = PolicyCreate(
        policy_code="TEMP-001",
        title="Temporary Household Assistance",
        version="1.0",
        assistance_type="temporary_household_support",
        jurisdiction="Nigeria",
        content=policy_content
    )

    policy = await PolicyIngestionService.ingest_policy(db_session, data)

    # Verify persistence
    result = await db_session.execute(select(Policy).where(Policy.id == policy.id))
    saved_policy = result.scalar_one()

    assert saved_policy.policy_code == "TEMP-001"
    assert saved_policy.title == "Temporary Household Assistance"

    # Retrieve associated chunks
    result = await db_session.execute(select(PolicyChunk).where(PolicyChunk.policy_id == policy.id).order_by(PolicyChunk.chunk_index))

    saved_chunks = result.scalars().all()

    assert len(saved_chunks) > 1

    for index, chunk in enumerate(saved_chunks):
        assert chunk.chunk_index == index
        assert chunk.content
        assert len(chunk.embedding) == 768

        # Fake provider embeds the legnth of the input text
        assert chunk.embedding[0] == pytest.approx(float(len(chunk.content)))

@pytest.mark.asyncio
async def test_embedding_failure_does_not_save_policy(db_session, monkeypatch):
    class FailingEmbeddingProvider:
        async def generate_embedding(self, text, task_type):
            raise EmbeddingProviderError("Simulate embedding failure")

    monkeypatch.setattr("app.services.policy_ingestion.GeminiEmbeddingProvider", FailingEmbeddingProvider)

    data = PolicyCreate(
        policy_code="FAIL-001",
        title="Test Policy",
        version="1.0",
        assistance_type="temporary_household_support",
        jurisdiction="Nigeria",
        content="Applicants must meet the eligibility requirements."
    )

    with pytest.raises(EmbeddingProviderError):
        await PolicyIngestionService.ingest_policy(db_session, data)

    result = await db_session.execute(select(Policy).where(Policy.policy_code == "FAIL-001"))

    assert result.scalar_one_or_none() is None

@pytest.mark.asyncio
async def test_database_failure_rolls_back_policy(db_session, monkeypatch):
    class FakeEmbeddingProvider:
        async def generate_embedding(self, text, task_type):
            return [0.1] * 768

    monkeypatch.setattr(
        "app.services.policy_ingestion.GeminiEmbeddingProvider",
        FakeEmbeddingProvider
    )

    data = PolicyCreate(
        policy_code="ROLLBACK-001",
        title="Rollback Test Policy",
        version="1.0",
        assistance_type="temporary_household_support",
        jurisdiction="Nigeria",
        content="Applicants must meet the eligibility requirements.",
    )

    with patch.object(db_session, "commit", side_effect=RuntimeError("Simulated database failure")):
        with pytest.raises(RuntimeError):
            await PolicyIngestionService.ingest_policy(db_session, data)

    result = await db_session.execute(select(Policy).where(Policy.policy_code == "ROLLBACK-001"))

    assert result.scalar_one_or_none() is None
