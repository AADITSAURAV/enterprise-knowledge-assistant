from __future__ import annotations
import json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.agents.orchestrator import run_pipeline, stream_pipeline
from app.core.llm import LLMUnavailableError
from app.db import crud
from app.db.database import get_db, SessionLocal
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


@router.post("/chat/stream")
def chat_stream(request: ChatRequest):
    """
    Same pipeline as /chat, but streams each agent's completion to the
    client as Server-Sent Events instead of waiting for the whole pipeline
    to finish. Powers the live agent-trace panel in the UI.

    The DB session is created manually here rather than via Depends(get_db):
    a Depends()-injected session closes as soon as this function returns
    the StreamingResponse object, before the generator below has actually
    run - which would break the final database write. Creating the session
    directly and closing it inside the generator's own finally block ties
    its lifetime to the real duration of the streamed response.
    """
    db = SessionLocal()

    if request.conversation_id is not None:
        conversation = crud.get_conversation(db, request.conversation_id)
        if conversation is None:
            db.close()
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = crud.create_conversation(db)

    chat_history = crud.get_history(db, conversation.id)
    crud.add_message(db, conversation.id, role="user", content=request.question)

    def event_generator():
        try:
            for event in stream_pipeline(request.question, chat_history=chat_history):
                if event["type"] == "step":
                    payload = {"type": "step", "agent": event["agent"], "detail": event["detail"]}
                    yield f"data: {json.dumps(payload)}\n\n"
                elif event["type"] == "final":
                    state = event["state"]
                    crud.add_message(
                        db, conversation.id, role="assistant",
                        content=state["final_answer"], sources=state.get("sources"),
                    )
                    payload = {
                        "type": "final",
                        "conversation_id": conversation.id,
                        "answer": state["final_answer"],
                        "sources": state.get("sources", []),
                        "provider_used": state.get("provider_used"),
                    }
                    yield f"data: {json.dumps(payload)}\n\n"
        except LLMUnavailableError as exc:
            yield f"data: {json.dumps({'type': 'error', 'detail': str(exc)})}\n\n"
        finally:
            db.close()

    return StreamingResponse(event_generator(), media_type="text/event-stream")
