from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlmodel import Session
from app.database import get_session
from app.services.upload import handle_upload

router = APIRouter(prefix="/upload", tags=["Upload"])


@router.post("/")
async def upload_pdf(
    file: UploadFile = File(...),
    userId: int = Form(...),  # ✅ changed to int
    session: Session = Depends(get_session)
    ):
    return await handle_upload(file, userId, session)