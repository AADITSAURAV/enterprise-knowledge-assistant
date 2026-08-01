from __future__ import annotations
from pydantic import BaseModel

class ChatRequest(BaseModel):
    question: str
    conversation_id: int | None = None

class SourceInfo(BaseModel):
    filename: str

class TraceStep(BaseModel):
    agent: str
    detail: str

class ChatResponse(BaseModel):
    conversation_id: int
    answer: str
    sources: list[SourceInfo]
    trace: list[TraceStep]
    provider_used: str | None = None
