from pydantic import BaseModel
from datetime import datetime


class TodoBase(BaseModel):
    title: str
    description: str | None
    due_date: datetime | None


class TodoCreate(TodoBase):
    pass


class TodoUpdate(BaseModel):
    title: str | None
    description: str | None
    due_date: datetime | None
    completed: bool | None


class TodoRead(TodoBase):
    id: int
    completed: bool
    owner_id: int
    created_at: datetime | None
    updated_at: datetime | None

    model_config = {"from_attributes": True}
