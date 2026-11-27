from uuid import UUID

from qdrant_client.models import (
    FieldCondition,
    Filter,
    MatchValue,
)

from app.features.ai_coach.embeddings import (
    generate_embedding,
)
from app.features.ai_coach.vector_store import (
    COLLECTION_NAME,
    ensure_collection,
    get_qdrant_client,
)


def retrieve_context(
    *,
    workspace_id: UUID,
    query: str,
    limit: int = 5,
) -> list[dict[str, object]]:
    ensure_collection()

    client = get_qdrant_client()

    query_embedding = generate_embedding(
        query
    )

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding,
        query_filter=Filter(
            must=[
                FieldCondition(
                    key="workspace_id",
                    match=MatchValue(
                        value=str(
                            workspace_id
                        )
                    ),
                )
            ]
        ),
        limit=limit,
        with_payload=True,
    )

    contexts: list[dict[str, object]] = []

    for point in results.points:
        payload = point.payload or {}

        contexts.append(
            {
                "score": point.score,
                "document_id": payload.get(
                    "document_id"
                ),
                "document_type": payload.get(
                    "document_type"
                ),
                "text": payload.get(
                    "text"
                ),
            }
        )

    return contexts