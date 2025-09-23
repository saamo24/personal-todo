from sqlalchemy.ext.asyncio import AsyncSession
from app.repository.todo_repository import TodoRepository
from app.schemas.todo.todo_schema import TodoCreate, TodoUpdate, TodoRead
from app.service.cache_service import CacheService
from datetime import datetime


class TodoService:
    def __init__(self, session: AsyncSession, cache: CacheService | None = None):
        self.repo = TodoRepository(session)
        self.cache = cache or CacheService()

    async def list_todos(
        self,
        owner_id: str,
        completed: bool | None = None,
        due_date: datetime | None = None,
    ) -> list[TodoRead]:
        if completed is None and due_date is None:
            cached = await self.cache.get_user_todos(owner_id)
            if cached is not None:
                return [TodoRead.model_validate(c) for c in cached]
        todos = await self.repo.list(owner_id, completed, due_date)
        out = [TodoRead.model_validate(t) for t in todos]
        if completed is None and due_date is None:
            await self.cache.set_user_todos(owner_id, [t.model_dump() for t in out])
        return out

    async def create_todo(self, owner_id: str, data: TodoCreate) -> TodoRead:
        t = await self.repo.create(owner_id=owner_id, **data.model_dump())
        await self.cache.invalidate_user_todos(owner_id)
        return TodoRead.model_validate(t)

    async def get_todo(self, owner_id: str, todo_id: str) -> TodoRead | None:
        t = await self.repo.get(todo_id, owner_id)
        if not t:
            return None
        return TodoRead.model_validate(t)

    async def update_todo(
        self, owner_id: str, todo_id: str, payload: TodoUpdate
    ) -> TodoRead | None:
        t = await self.repo.get(todo_id, owner_id)
        if not t:
            return None
        data = {k: v for k, v in payload.model_dump().items() if v is not None}
        t = await self.repo.update(t, data)
        await self.cache.invalidate_user_todos(owner_id)
        return TodoRead.model_validate(t)

    async def delete_todo(self, owner_id: str, todo_id: str) -> bool:
        t = await self.repo.get(todo_id, owner_id)
        if not t:
            return False
        await self.repo.delete(t)
        await self.cache.invalidate_user_todos(owner_id)
        return True

    async def set_is_completed(self, owner_id: str, todo_id: str) -> TodoRead | None:
        todo = await self.repo.get(todo_id, owner_id)
        if not todo:
            return None
        todo = await self.repo.update(todo, {"is_completed": not todo.is_completed})
        await self.cache.invalidate_user_todos(owner_id)
        return TodoRead.model_validate(todo)
