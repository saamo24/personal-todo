from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from app.schemas.todo.todo_schema import TodoCreate, TodoUpdate, TodoRead
from app.service.todo_service import TodoService
from app.service.cache_service import CacheService
from app.core.auth import get_current_user
from app.core.db import get_async_session

router = APIRouter(prefix="/todo", tags=["todo"])


async def get_cache_service():
    return CacheService()


async def get_todo_service(
    session: AsyncSession = Depends(get_async_session),
    cache: CacheService = Depends(get_cache_service),
):
    return TodoService(session, cache)


@router.get("/", response_model=list[TodoRead])
async def list_todos(
    completed: bool | None = Query(None),
    due_date: datetime | None = Query(None),
    current_user=Depends(get_current_user),
    svc: TodoService = Depends(get_todo_service),
):
    return await svc.list_todos(current_user.id, completed=completed, due_date=due_date)


@router.post("/", response_model=TodoRead, status_code=status.HTTP_201_CREATED)
async def create_todo(
    payload: TodoCreate,
    current_user=Depends(get_current_user),
    svc: TodoService = Depends(get_todo_service),
):
    return await svc.create_todo(current_user.id, payload)


@router.get("/{todo_id}", response_model=TodoRead)
async def get_todo(
    todo_id: str,
    current_user=Depends(get_current_user),
    svc: TodoService = Depends(get_todo_service),
):
    todo = await svc.get_todo(current_user.id, todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo


@router.put("/{todo_id}", response_model=TodoRead)
async def update_todo(
    todo_id: str,
    payload: TodoUpdate,
    current_user=Depends(get_current_user),
    svc: TodoService = Depends(get_todo_service),
):
    todo = await svc.update_todo(current_user.id, todo_id, payload)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(
    todo_id: str,
    current_user=Depends(get_current_user),
    svc: TodoService = Depends(get_todo_service),
):
    ok = await svc.delete_todo(current_user.id, todo_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Todo not found")
    return


@router.post("/{todo_id}/set-is-completed", response_model=TodoRead)
async def set_is_completed(
    todo_id: str,
    current_user=Depends(get_current_user),
    svc: TodoService = Depends(get_todo_service),
):
    todo = await svc.set_is_completed(current_user.id, todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo
