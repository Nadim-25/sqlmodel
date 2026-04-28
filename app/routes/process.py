from fastapi import APIRouter, Depends
from sqlmodel import Session, select
import os
from app.database import get_session
from app.models import Document
from app.services.pdf import extract_text, chunk_text
from app.services.embedding import create_embedding

router = APIRouter()

UPLOAD_DIR = "uploads"

@router.post("/process/{document_id}")
async def process_document(
    document_id: int,   # ✅ now INTEGER
    session: Session = Depends(get_session)
):
    try:
        # ✅ 1. Get document using ORM
        statement = select(Document).where(Document.id == document_id)
        doc = session.exec(statement).first()

        if not doc:
            return {"error": "Document not found"}

        if doc.processed:
            return {"message": "Already processed"}

        # ✅ 2. File path
        file_path = os.path.join(UPLOAD_DIR, f"{document_id}.pdf")

        if not os.path.exists(file_path):
            return {"error": "File not found on server"}

        # ✅ 3. Extract text
        text = extract_text(file_path)

        if not text.strip():
            return {"error": "No text found"}

        # ✅ 4. Chunk
        chunks = chunk_text(text)

        # ✅ 5. Embed + store (RAW SQL for pgvector)
        from sqlalchemy import text

        for chunk in chunks:
            embedding = create_embedding(chunk)
            embedding_str = "[" + ",".join(map(str, embedding)) + "]"

            session.execute(
                text("""
                INSERT INTO embeddings (document_id, content, embedding)
                VALUES (:document_id, :content, :embedding)
                """),
            {
                "document_id": document_id,
                "content": chunk,
                "embedding": embedding_str,
            }
        )

        # ✅ 6. Mark processed
        doc.processed = True
        session.add(doc)

        # ✅ commit everything
        session.commit()

        return {
            "message": "Processing completed",
            "chunks": len(chunks)
        }

    except Exception as e:
        session.rollback()
        return {"error": str(e)}