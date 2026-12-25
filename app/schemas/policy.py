from pydantic import BaseModel, Field

class PolicyCreate(BaseModel):
    policy_code: str = Field(min_length=1, max_length=50)
    title: str = Field(min_length=1, max_length=200)
    version: str = Field(min_length=1, max_length=30)
    assistance_type: str = Field(min_length=1, max_length=100)
    jurisdiction: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1)

class RetrievedPolicyChunk(BaseModel):
    policy_code: str
    policy_title: str
    policy_version: str
    assistance_type: str
    jurisdiction: str
    content: str
    similarity_score: float
