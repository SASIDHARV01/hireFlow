from functools import lru_cache
from hashlib import sha256

from fastapi import HTTPException, Request, status
from redis import Redis
from redis.exceptions import RedisError

from app.core.config import settings


@lru_cache(maxsize=1)
def get_rate_limit_client() -> Redis:
    return Redis.from_url(
        settings.redis_url,
        socket_connect_timeout=1,
        socket_timeout=1,
    )


def _digest(value: str) -> str:
    return sha256(value.encode("utf-8")).hexdigest()


def enforce_auth_rate_limit(request: Request, *, email: str) -> None:
    if not settings.auth_rate_limit_enabled:
        return

    client_host = request.client.host if request.client else "unknown"
    keys = [
        f"hireflow:rate-limit:auth:ip:{_digest(client_host)}",
        f"hireflow:rate-limit:auth:account:{_digest(email.strip().lower())}",
    ]

    try:
        client = get_rate_limit_client()
        pipeline = client.pipeline(transaction=True)
        for key in keys:
            pipeline.incr(key)
            pipeline.expire(
                key,
                settings.auth_rate_limit_window_seconds,
                nx=True,
            )
        results = pipeline.execute()
        counts = [int(results[index]) for index in range(0, len(results), 2)]

        if all(count <= settings.auth_rate_limit_attempts for count in counts):
            return

        retry_after = max(
            (
                ttl
                if (ttl := int(client.ttl(key))) > 0
                else settings.auth_rate_limit_window_seconds
            )
            for key, count in zip(keys, counts, strict=True)
            if count > settings.auth_rate_limit_attempts
        )
    except RedisError as error:
        if settings.app_env == "production":
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Authentication temporarily unavailable.",
            ) from error
        return

    raise HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail="Too many authentication attempts. Try again later.",
        headers={"Retry-After": str(retry_after)},
    )
