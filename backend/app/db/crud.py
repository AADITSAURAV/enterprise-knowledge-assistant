from __future__ import annotations
import json
from sqlalchemy.orm import Session
from app.models.db_models import Conversation, Message

def create_conversation(db: Session) -> Conversation:
    conversation = Conversation()
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation

def get_conversation(db: Session, conversation_id: int):
    return db.get(Conversation, conversation_id)

def add_message(db: Session, conversation_id: int, role: str, content: str, sources=None) -> Message:
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
        sources_json=json.dumps(sources) if sources else None,
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message

def get_history(db: Session, conversation_id: int) -> list[tuple[str, str]]:
    conversation = get_conversation(db, conversation_id)
    if conversation is None:
        return []
    return [(m.role, m.content) for m in conversation.messages]
