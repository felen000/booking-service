import json
from typing import Annotated, Any

from fastapi import Depends
from redis.asyncio import Redis

from app.config import settings


async def get_redis_connection():
    async with Redis.from_url(settings.REDIS_URL + "/1", decode_responses=True) as r:
        yield r


RedisConnectionDep = Annotated[Redis, Depends(get_redis_connection)]


class RedisCache:
    def __init__(
        self,
        redis: RedisConnectionDep,
        cache_ttl_seconds: int = settings.CACHE_TTL_SECONDS,
    ) -> None:
        self.cache = redis
        self.cache_ttl = cache_ttl_seconds

    async def set(self, key: str, value: Any) -> None:
        await self.cache.set(key, json.dumps(value), ex=self.cache_ttl)

    async def get(self, key: str) -> Any | None:
        value = await self.cache.get(key)

        if value:
            return json.loads(value)

    async def delete(self, key: str) -> None:
        await self.cache.delete(key)

    async def clear_search_cache(self, prefix: str):
        async for key in self.cache.scan_iter(f"{prefix}:search:*"):
            await self.cache.delete(key)


def get_redis(redis: RedisConnectionDep) -> RedisCache:
    return RedisCache(redis)


RedisCacheDep = Annotated[RedisCache, Depends(get_redis)]
