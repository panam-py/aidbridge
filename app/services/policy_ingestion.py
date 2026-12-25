from sqlalchemy.ext.asyncio import AsyncSession

from app.models.policy import Policy, PolicyChunk
from app.schemas.policy import PolicyCreate
from app.services.policy_chunking import chunk_policy_text
from app.services.llm.embeddings import GeminiEmbeddingProvider, EmbeddingProviderError

class PolicyIngestionService:
    @staticmethod
    async def ingest_policy(db: AsyncSession, data: PolicyCreate) -> Policy:
        db_operation_started = False
        try:
            # Split into chunks 
            chunks = chunk_policy_text(data.content)

            if not chunks:
                raise ValueError("Policy content cannot be empty.")

            # Generate embeddings before opening the DB transaction.
            provider = GeminiEmbeddingProvider()

            embeddings = []

            for chunk in chunks:
                embedding = await provider.generate_embedding(chunk, "RETRIEVAL_DOCUMENT")
                embeddings.append(embedding)

            db_operation_started = True
            # Create policy record
            policy = Policy(
                policy_code=data.policy_code,
                title=data.title,
                version=data.version,
                assistance_type=data.assistance_type,
                jurisdiction=data.jurisdiction,
                content=data.content,
            )

            db.add(policy)

            # Insert the policy first to obtain its DB ID
            await db.flush()

            # Create a record for each chunk
            policy_chunks = [
                PolicyChunk(
                    policy_id=policy.id,
                    chunk_index = index,
                    content = chunk,
                    embedding = embedding
                ) for index, (chunk, embedding) in enumerate(zip(chunks, embeddings))
            ]

            db.add_all(policy_chunks)

            # Commit the policy and all chunks together
            await db.commit()
            await db.refresh(policy)

            return policy
        except EmbeddingProviderError:
            raise
        except Exception:
            if db_operation_started:
                await db.rollback()
            raise