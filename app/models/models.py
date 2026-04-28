from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime, timezone
from typing import Optional, List

class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    password: str
    role: str = Field(default="user", index=True)
    createdAt: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    chats: list["Chat"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"cascade": "all, delete"}
    )


class Chat(SQLModel, table=True):
    __tablename__ = "chat"

    id: Optional[int] = Field(default=None, primary_key=True)

    user_id: int = Field(
        nullable=False,
        foreign_key="user.id",
        sa_column_kwargs={"name": "userId"}
    )

    user: Optional["User"] = Relationship(back_populates="chats")

    # 🔥 Relationship (one-to-many)
    messages: List["Message"] = Relationship(back_populates="chat")




class Message(SQLModel, table=True):
    __tablename__ = "message"

    id: Optional[int] = Field(default=None, primary_key=True)

    # 🔥 Foreign key to Chat
    chat_id: int = Field(
        foreign_key="chat.id",
        nullable=False,
        sa_column_kwargs={"name": "chatId"}
    )
    role: str
    content: str
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column_kwargs={"name": "createdAt"}
    )

    # messages: list["Message"] = Relationship(
    # back_populates="chat",
    # sa_relationship_kwargs={"cascade": "all, delete"}
    # )

    # 🔥 Relationship (many-to-one)
    chat: Optional["Chat"] = Relationship(back_populates="messages")


class Document(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    userId: int = Field(foreign_key="user.id", index=True)
    fileName: str
    processed: bool = Field(default=False)
    createdAt: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )