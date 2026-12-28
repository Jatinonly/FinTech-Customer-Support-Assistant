from pydantic import BaseModel, Field, field_validator
from typing import Literal
from app.config import CATEGORIES

class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    conversation_id: str = Field(min_length=8, max_length=100, pattern=r"^[a-zA-Z0-9_-]+$")
    category: str | None = None

    @field_validator("question")
    @classmethod
    def nonblank(cls, value):
        if not value.strip():
            raise ValueError("Question cannot be blank.")
        return value.strip()

    @field_validator("category")
    @classmethod
    def valid_category(cls, value):
        if value and value not in CATEGORIES.values():
            raise ValueError("Unknown category.")
        return value

class Citation(BaseModel):
    id: str
    quote: str = Field(min_length=10)

class Claim(BaseModel):
    text: str
    citations: list[Citation] = Field(min_length=1)

class GroundedAnswer(BaseModel):
    status: Literal["answered", "insufficient_evidence"]
    claims: list[Claim] = Field(default_factory=list)

class SourceResponse(BaseModel):
    id: str
    source: str
    page: int
    end_page: int
    section: str
    category: str
    clause: str = ""
    faq_id: str = ""
    effective_date: str = ""
    document_code: str = ""
    kind: str = ""
    text: str
    rerank_score: float | None = None
    quotes: list[str]
    citation_number: int

class ChatResponse(BaseModel):
    status: Literal["answered", "insufficient_evidence"]
    answer: str
    sources: list[SourceResponse]
    retrieved_count: int
    latency_ms: int

