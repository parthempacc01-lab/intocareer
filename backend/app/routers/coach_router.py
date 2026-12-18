from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Conversation, ConversationMessage, User
from app.services.coach_orchestrator import run_coach_pipeline

router = APIRouter(prefix="/api/coach", tags=["AI Career Coach"])


class CoachAskRequest(BaseModel):
    question: str
    conversation_id: Optional[int] = None


@router.get("/conversations")
def list_conversations(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return (
        db.query(Conversation)
        .filter(Conversation.user_id == user.id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )


@router.get("/conversations/{conversation_id}/messages")
def list_messages(conversation_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    conv = db.query(Conversation).filter(Conversation.id == conversation_id, Conversation.user_id == user.id).first()
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    return (
        db.query(ConversationMessage)
        .filter(ConversationMessage.conversation_id == conv.id)
        .order_by(ConversationMessage.created_at.asc())
        .all()
    )


@router.post("/ask", status_code=status.HTTP_201_CREATED)
def ask_coach(payload: CoachAskRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if payload.conversation_id:
        conv = (
            db.query(Conversation)
            .filter(Conversation.id == payload.conversation_id, Conversation.user_id == user.id)
            .first()
        )
        if not conv:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    else:
        conv = Conversation(user_id=user.id, title=payload.question[:80])
        db.add(conv)
        db.flush()

    db.add(ConversationMessage(conversation_id=conv.id, role="user", content=payload.question))
    result = run_coach_pipeline(db, user, conv.id, payload.question)
    assistant_msg = ConversationMessage(
        conversation_id=conv.id,
        role="assistant",
        content=result["answer"],
        evidence=result["evidence"],
        uncertainty_notes=result["uncertainty_notes"],
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)
    return {
        "conversation_id": conv.id,
        "message": {
            "id": assistant_msg.id,
            "role": assistant_msg.role,
            "content": assistant_msg.content,
            "evidence": assistant_msg.evidence,
            "uncertainty_notes": assistant_msg.uncertainty_notes,
        },
    }
