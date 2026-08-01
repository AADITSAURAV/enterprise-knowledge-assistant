from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.agents.orchestrator import run_pipeline
from app.core.llm import LLMUnavailableError
from app.db import crud
from app.db.database import get_db
from app.models.schemas import ChatRequest, ChatResponse, SourceInfo, TraceStep

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    if request.conversation_id is not None:
        conversation = crud.get_conversation(db, request.conversation_id)
        if conversation is None:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = crud.create_conversation(db)

    chat_history = crud.get_history(db, conversation.id)
    crud.add_message(db, conversation.id, role="user", content=request.question)

    try:
        result = run_pipeline(request.question, chat_history=chat_history)
    except LLMUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    crud.add_message(
        db, conversation.id, role="assistant",
        content=result["final_answer"], sources=result.get("sources"),
    )

    return ChatResponse(
        conversation_id=conversation.id,
        answer=result["final_answer"],
        sources=[SourceInfo(**s) for s in result.get("sources", [])],
        trace=[TraceStep(**t) for t in result.get("trace", [])],
        provider_used=result.get("provider_used"),
    )
