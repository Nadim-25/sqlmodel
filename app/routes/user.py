from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.database import get_session
from app.models import User

router = APIRouter(prefix="/users", tags=["Users"])

# Create user
@router.post("/")
def create_user(user: User, session: Session = Depends(get_session)):
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

# Get all users
@router.get("/")
def get_users(session: Session = Depends(get_session)):
    return session.exec(select(User)).all()


# Get single user
@router.get("/{user_id}")
def get_user(user_id: int, session: Session = Depends(get_session)):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# ✅ Update user (partial update)
@router.patch("/{user_id}")
def update_user(user_id: int, updated_data: dict, session: Session = Depends(get_session)):
    user = session.get(User, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Update only provided fields
    for key, value in updated_data.items():
        setattr(user, key, value)

    session.add(user)
    session.commit()
    session.refresh(user)

    return user

# ✅ Delete user
@router.delete("/{user_id}")
def delete_user(user_id: int, session: Session = Depends(get_session)):
    user = session.get(User, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    session.delete(user)
    session.commit()

    return {"message": "User deleted successfully"}

@router.post("/create-user")
def create_my_user(user: User, session: Session = Depends(get_session)):
    existing_user = session.exec(select(User).where(User.email == user.email)).first()
    
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="User already exists"
        )
    session.add(user)
    session.commit()
    session.refresh(user)

    return {
        "message": "User created successfully",
        "user": user
    }