import logging
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from qdrant_client import QdrantClient
from redis import Redis
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.pool import NullPool

from app.core.config import settings


logger = logging.getLogger(__name__)
router = APIRouter()
DependencyCheck = Callable[[], None]


@lru_cache(maxsize=1)
def get_readiness_postgres_engine() -> Engine:
    return create_engine(
        settings.database_url,
        poolclass=NullPool,
        connect_args={
            "connect_timeout": settings.health_check_timeout_seconds,
        },
    )


@lru_cache(maxsize=1)
def get_readiness_redis_client() -> Redis:
    return Redis.from_url(
        settings.redis_url,
        socket_connect_timeout=settings.health_check_timeout_seconds,
        socket_timeout=settings.health_check_timeout_seconds,
    )


@lru_cache(maxsize=1)
def get_readiness_qdrant_client() -> QdrantClient:
    return QdrantClient(
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key or None,
        timeout=settings.health_check_timeout_seconds,
    )


def check_postgresql() -> None:
    with get_readiness_postgres_engine().connect() as connection:
        connection.execute(text("SELECT 1"))


def check_redis() -> None:
    if not get_readiness_redis_client().ping():
        raise RuntimeError("Redis ping failed")


def check_qdrant() -> None:
    get_readiness_qdrant_client().get_collections()


DEPENDENCY_CHECKS: dict[str, DependencyCheck] = {
    "postgresql": check_postgresql,
    "redis": check_redis,
    "qdrant": check_qdrant,
}


def run_readiness_checks(
    checks: Mapping[str, DependencyCheck] | None = None,
) -> dict[str, str]:
    selected = checks or DEPENDENCY_CHECKS
    results: dict[str, str] = {}

    with ThreadPoolExecutor(max_workers=len(selected)) as executor:
        futures = {
            name: executor.submit(check)
            for name, check in selected.items()
        }
        for name, future in futures.items():
            try:
                future.result()
                results[name] = "ready"
            except Exception as error:
                results[name] = "unavailable"
                logger.warning(
                    "Dependency readiness check failed",
                    extra={
                        "event": "dependency_unavailable",
                        "dependency": name,
                        "error_type": type(error).__name__,
                    },
                )

    return results


@router.get("/ready", response_model=None)
def readiness() -> JSONResponse:
    checks = run_readiness_checks()
    is_ready = all(value == "ready" for value in checks.values())
    return JSONResponse(
        status_code=(
            status.HTTP_200_OK
            if is_ready
            else status.HTTP_503_SERVICE_UNAVAILABLE
        ),
        content={
            "status": "ready" if is_ready else "not_ready",
            "checks": checks,
        },
        headers={"Cache-Control": "no-store"},
    )
