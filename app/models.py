"""Pydantic request / response models for the API."""
from pydantic import BaseModel, Field
from typing import Optional


class ChatMessage(BaseModel):
    role: str = Field(..., description="'user' or 'assistant'")
    content: str


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    conversation_history: list[ChatMessage] = Field(default_factory=list)
    category_filter: Optional[str] = Field(
        default=None,
        description="Optional category to restrict retrieval: placements, academics, hostel, fees, committees, etc."
    )


class SourceAttribution(BaseModel):
    chunk_text: str
    source: str = ""
    category: str = ""
    score: float = 0.0


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceAttribution] = Field(default_factory=list)
    expanded_query: Optional[str] = None
    debug_chunks: list[str] = Field(default_factory=list, description="Raw chunk texts used (for debugging)")


class AdminUploadResponse(BaseModel):
    status: str
    filename: str
    chunks_created: int
    message: str
