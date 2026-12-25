from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.policy import RetrievedPolicyChunk
from app.models.policy import Policy, PolicyChunk
from app.services.llm.embeddings import GeminiEmbeddingProvider

class PolicyRetrievalService:
    @staticmethod
    async def retrieve_relevant_chunks(db: AsyncSession, query: str, top_k: int = 5):
        provider = GeminiEmbeddingProvider()

        query_embedding = await provider.generate_embedding(query, "RETRIEVAL_QUERY")
        distance = PolicyChunk.embedding.cosine_distance(query_embedding)

        stmt = (
            select(PolicyChunk, Policy, distance.label("distance"))
            .join(Policy)
            .where(Policy.is_active.is_(True))
            .order_by(distance)
            .limit(top_k)
        )

        result = await db.execute(stmt)

        rows = result.all()

        return [
            RetrievedPolicyChunk(
                policy_code=policy.policy_code,
                policy_title=policy.title,
                policy_version=policy.version,
                assistance_type=policy.assistance_type,
                jurisdiction=policy.jurisdiction,
                content=chunk.content,
                similarity_score=1-distance_value
            ) for chunk, policy, distance_value in rows
        ]

    