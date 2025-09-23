import redis.asyncio as redis
import json
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)


class CacheService:
    def __init__(self, redis_url: str | None = None):
        self._url = redis_url or settings.redis_url
        self._client = None

    async def _get(self):
        if self._client is None:
            try:
                self._client = redis.from_url(
                    self._url, encoding="utf-8", decode_responses=True
                )
                await self._client.ping()
            except Exception as e:
                logger.warning(f"Redis connection failed: {e}")
                self._client = None
        return self._client

    async def get_user_todos(self, user_id: str) -> list | None:
        try:
            r = await self._get()
            if r is None:
                return None
            key = f"user:{user_id}:todos"
            raw = await r.get(key)
            if not raw:
                return None
            return json.loads(raw)
        except Exception as e:
            logger.warning(f"Cache get failed: {e}")
            return None

    async def set_user_todos(self, user_id: str, todos: list, ttl: int = 60):
        try:
            r = await self._get()
            if r is None:
                return
            key = f"user:{user_id}:todos"
            await r.set(key, json.dumps(todos), ex=ttl)
        except Exception as e:
            logger.warning(f"Cache set failed: {e}")

    async def invalidate_user_todos(self, user_id: str):
        try:
            r = await self._get()
            if r is None:
                return
            key = f"user:{user_id}:todos"
            await r.delete(key)
        except Exception as e:
            logger.warning(f"Cache invalidate failed: {e}")
