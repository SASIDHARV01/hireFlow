from functools import lru_cache

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
)

from app.core.config import settings


COLLECTION_NAME = "hireflow_user_context"

VECTOR_SIZE = 384


@lru_cache(maxsize=1)
def get_qdrant_client() -> QdrantClient:
    return QdrantClient(
        url=settings.QDRANT_URL,
        api_key=settings.qdrant_api_key or None,
    )


def ensure_collection() -> None:
    client = get_qdrant_client()

    if client.collection_exists(
        collection_name=COLLECTION_NAME,
    ):
        return

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=VECTOR_SIZE,
            distance=Distance.COSINE,
        ),
    )
