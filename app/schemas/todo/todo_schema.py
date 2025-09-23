from pydantic import BaseModel
from datetime import datetime, date


class TodoBase(BaseModel):
    title: str
    description: str | None = None
    due_date: date | None = None


class TodoCreate(TodoBase):
    pass


class TodoUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    due_date: date | None = None
    is_completed: bool | None = None


class TodoRead(TodoBase):
    id: str
    is_completed: bool
    owner_id: str
    created_at: datetime | None
    updated_at: datetime | None

    model_config = {"from_attributes": True}
