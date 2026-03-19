import json
import logging

import redis
from app.core.config import settings

logger = logging.getLogger(__name__)

r = None


def get_redis_client():
    """延迟初始化 Redis 客户端，避免导入阶段失败后永久不可用。"""
    global r

    if not settings.USE_CACHE:
        return None

    if r is not None:
        return r

    try:
        client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            password=settings.REDIS_PASSWORD,
            db=settings.REDIS_DB,
            decode_responses=True,
            socket_timeout=2,
        )
        client.ping()
        r = client
    except Exception as exc:
        logger.warning("Redis cache unavailable: %s", exc)
        r = None

    return r


def is_cache_available() -> bool:
    return settings.USE_CACHE and get_redis_client() is not None

async def get_cached_analysis(cache_key: str):
    """读取缓存"""
    client = get_redis_client()
    if not client:
        return None
    try:
        data = client.get(cache_key)
        return json.loads(data) if data else None
    except Exception:
        return None

async def set_analysis_cache(cache_key: str, result_dict: dict):
    """写入缓存，设置 24 小时过期"""
    client = get_redis_client()
    if not client:
        return
    try:
        # 使用 setex 原子操作：Key, Seconds, Value
        client.setex(cache_key, 86400, json.dumps(result_dict, ensure_ascii=False))
    except Exception:
        pass # 缓存写入失败不应影响主业务返回