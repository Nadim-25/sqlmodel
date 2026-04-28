from fastapi import APIRouter, Depends
from sqlmodel import Session, select
import os

from app.database import get_session
from app.models import Document

router = APIRouter()

UPLOAD_DIR = "uploads"


# =========================
# DELETE DOCUMENT
# =========================
@router.delete("/delete-document/{doc_id}")
async def delete_document(
    doc_id: int,   # ✅ now INTEGER
    session: Session = Depends(get_session)
):
    try:
        # ✅ 1. Get document
        doc = session.get(Document, doc_id)

        if not doc:
            return {"error": "Document not found"}

        # ✅ 2. Delete file from server
        file_path = os.path.join(UPLOAD_DIR, f"{doc_id}.pdf")

        if os.path.exists(file_path):
            os.remove(file_path)

        # ✅ 3. Delete from DB (CASCADE will remove embeddings)
        session.delete(doc)
        session.commit()

        return {"message": "Deleted successfully"}

    except Exception as e:
        session.rollback()
        return {"error": str(e)}


# =========================
# GET DOCUMENTS
# =========================
@router.get("/documents")
async def get_documents(session: Session = Depends(get_session)):
    try:
        statement = select(Document).order_by(Document.created_at.desc())
        docs = session.exec(statement).all()

        return docs

    except Exception as e:
        return {"error": str(e)}