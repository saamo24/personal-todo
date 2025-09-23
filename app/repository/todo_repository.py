from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.todo import Todo
from datetime import datetime


class TodoRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, owner_id: str, **data) -> Todo:
        todo = Todo(
            owner_id=owner_id,
            title=data.get("title"),
            description=data.get("description"),
            due_date=data.get("due_date"),
            is_completed=data.get("is_completed", False),
            created_at=datetime.utcnow(),
        )

        self.session.add(todo)
        await self.session.commit()
        await self.session.refresh(todo)
        return todo

    async def get(self, todo_id: str, owner_id: str) -> Todo | None:
        query = await self.session.execute(
            select(Todo).where(Todo.id == todo_id, Todo.owner_id == owner_id)
        )
        return query.scalars().first()

    async def list(
        self,
        owner_id: str,
        completed: bool | None = None,
        due_date: datetime | None = None,
    ) -> list[Todo]:
        query = select(Todo).where(Todo.owner_id == owner_id)
        if completed is not None:
            query = query.where(Todo.is_completed == completed)
        if due_date is not None:
            query = query.where(Todo.due_date == due_date)
        query = query.order_by(Todo.created_at.desc())
        res = await self.session.execute(query)
        return res.scalars().all()

    async def update(self, todo: Todo, data: dict) -> Todo:
        for k, v in data.items():
            setattr(todo, k, v)
        self.session.add(todo)
        await self.session.commit()
        await self.session.refresh(todo)
        return todo

    async def delete(self, todo: Todo) -> None:
        await self.session.delete(todo)
        await self.session.commit()
