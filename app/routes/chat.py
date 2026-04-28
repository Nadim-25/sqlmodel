from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlmodel import Session, select
from openai import OpenAI
import os
from typing import Optional, List
from app.database import get_session
from app.models import Chat, Message
from app.services.embedding import create_embedding
from app.services.search import search_similar_chunks

router = APIRouter()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# =========================
# REQUEST SCHEMA
# =========================
class ChatRequest(BaseModel):
    chatId: Optional[str] = None   # UUID string
    userId: int = Field(..., description="User ID is required")
    question: str


# =========================
# CREATE CHAT
# =========================
def create_chat(session: Session, user_id: int) -> str:
    if not user_id:
        raise ValueError("user_id cannot be None")

    chat = Chat(user_id=user_id)

    session.add(chat)
    session.commit()
    session.refresh(chat)

    return chat.id


# =========================
# GET HISTORY
# =========================
def get_history(session: Session, chat_id: str, limit: int = 20) -> List[dict]:
    statement = (
        select(Message)
        .where(Message.chat_id == chat_id)
        .order_by(Message.created_at.asc())
        .limit(limit)
    )

    messages = session.exec(statement).all()

    return [{"role": m.role, "content": m.content} for m in messages]


# =========================
# GET CHAT (for frontend)
# =========================
@router.get("/chat/{chat_id}")
def get_chat(chat_id: str, session: Session = Depends(get_session)):
    try:
        history = get_history(session, chat_id, limit=50)

        return {"messages": history}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =========================
# CHAT API
# =========================
@router.post("/chat")
def chat(req: ChatRequest, session: Session = Depends(get_session)):
    try:
        chat_id = req.chatId
        user_id = req.userId
        question = req.question

        # ✅ Safety check (fixes your error)
        if user_id is None:
            raise HTTPException(status_code=400, detail="userId is required")

        # =========================
        # CREATE CHAT IF NOT EXISTS
        # =========================
        if chat_id:
            chat = session.exec(
                select(Chat).where(Chat.chat_id == chat_id)
            ).first()

            if not chat:
                raise HTTPException(status_code=404, detail="Chat not found")
        else:
            chat_id = create_chat(session, user_id)

        # =========================
        # GET HISTORY
        # =========================
        history = get_history(session, chat_id)

        # =========================
        # BUILD MESSAGES
        # =========================
        messages = [
            {
                "role": "system",
                "content": """You are a helpful AI assistant that answers questions ONLY from the provided context.

Rules:
- Use ONLY the given context
- If answer is not found, say "I don't know based on the document"
- Do NOT hallucinate
- Keep answers concise and clear
"""
            }
        ]

        messages.extend(history)

        # =========================
        # RAG (VECTOR SEARCH)
        # =========================
        query_embedding = create_embedding(question)
        contexts = search_similar_chunks(session, query_embedding)

        context_text = "\n\n".join(contexts)

        # =========================
        # FINAL USER MESSAGE
        # =========================
        messages.append({
            "role": "user",
            "content": f"""
Context:
{context_text}

Question:
{question}
"""
        })

        # =========================
        # OPENAI CALL
        # =========================
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )

        answer = response.choices[0].message.content

        # =========================
        # SAVE MESSAGES
        # =========================
        user_msg = Message(
            chat_id=chat_id,
            role="user",
            content=question
        )

        ai_msg = Message(
            chat_id=chat_id,
            role="assistant",
            content=answer
        )

        session.add(user_msg)
        session.add(ai_msg)
        session.commit()

        # =========================
        # RESPONSE
        # =========================
        return {
            "chatId": chat_id,
            "answer": answer
        }

    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/chat/{chat_id}")
def delete_chat(chat_id: int, session: Session = Depends(get_session)):
    try:
        # =========================
        # 1. FIND CHAT
        # =========================
        chat = session.exec(
            select(Chat).where(Chat.id == chat_id)
        ).first()

        if not chat:
            raise HTTPException(status_code=404, detail="Chat not found")

        # =========================
        # 2. DELETE MESSAGES FIRST (IMPORTANT)
        # =========================
        messages = session.exec(
            select(Message).where(Message.chat_id == chat_id)
        ).all()

        for msg in messages:
            session.delete(msg)

        # =========================
        # 3. DELETE CHAT
        # =========================
        session.delete(chat)
        session.commit()

        return {
            "message": "Chat deleted successfully",
            "chatId": chat_id
        }

    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))