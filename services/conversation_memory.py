"""Minimal persisted conversation history."""
from uuid import uuid4
from database.models import ConversationMessage

def new_conversation_id():
    return str(uuid4())

def add_message(session, conversation_id, role, content, machine_id=None):
    if role not in {"user","assistant","system"}:
        raise ValueError("role must be user, assistant, or system")
    if not content or not content.strip():
        raise ValueError("content cannot be empty")
    row=ConversationMessage(conversation_id=conversation_id,machine_id=machine_id,
                            role=role,content=content.strip())
    session.add(row); session.commit(); session.refresh(row)
    return row

def get_history(session, conversation_id, limit=30):
    if limit < 1: raise ValueError("limit must be positive")
    return list(session.query(ConversationMessage).filter_by(conversation_id=conversation_id)
                .order_by(ConversationMessage.created_at.desc()).limit(limit))[::-1]
