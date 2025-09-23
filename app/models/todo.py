from typing import Optional
from datetime import datetime
from sqlmodel import Field, SQLModel, Relationship
from uuid import uuid4

from app.models.user import User


class Todo(SQLModel, table=True):
    __tablename__ = "todos"

    id: str = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    title: str = Field(max_length=256, nullable=False)
    description: Optional[str] = Field(default=None, max_length=1024)
    is_completed: bool = Field(default=False, nullable=False)
    due_date: Optional[datetime] = Field(default=None)
    owner_id: str = Field(foreign_key="users.id", nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = Field(default_factory=datetime.utcnow)

    owner: Optional[User] = Relationship(back_populates="todos")
