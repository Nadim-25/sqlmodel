import os
from fastapi import HTTPException
from sqlmodel import Session

from app.models import Document, User

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


async def handle_upload(file, user_id: int, session: Session):
    # ✅ Validate file type
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    # ✅ Check user exists
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # ✅ Save file (temporary name first)
    content = await file.read()

    # create DB record first (so we get auto ID)
    document = Document(
        userId=user_id,
        fileName=file.filename,
        processed=False
    )

    session.add(document)
    session.commit()
    session.refresh(document)

    # ✅ Use DB-generated ID for filename
    file_path = os.path.join(UPLOAD_DIR, f"{document.id}.pdf")

    with open(file_path, "wb") as f:
        f.write(content)

    return {
        "message": "Upload successful",
        "document": {
            "id": document.id,
            "fileName": document.fileName
        }
    }