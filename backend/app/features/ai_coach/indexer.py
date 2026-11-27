from uuid import UUID, uuid5, NAMESPACE_URL

from qdrant_client.models import (
    FieldCondition,
    Filter,
    MatchValue,
    PointStruct,
)

from app.features.ai_coach.chunker import (
    chunk_text,
)
from app.features.ai_coach.embeddings import (
    generate_embedding,
)
from app.features.ai_coach.vector_store import (
    COLLECTION_NAME,
    ensure_collection,
    get_qdrant_client,
)


def delete_document_vectors(
    *,
    workspace_id: UUID,
    document_id: UUID,
    document_type: str,
) -> None:
    ensure_collection()

    client = get_qdrant_client()

    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=Filter(
            must=[
                FieldCondition(
                    key="workspace_id",
                    match=MatchValue(
                        value=str(workspace_id)
                    ),
                ),
                FieldCondition(
                    key="document_id",
                    match=MatchValue(
                        value=str(document_id)
                    ),
                ),
                FieldCondition(
                    key="document_type",
                    match=MatchValue(
                        value=document_type
                    ),
                ),
            ]
        ),
        wait=True,
    )


def _build_point_id(
    *,
    workspace_id: UUID,
    document_id: UUID,
    document_type: str,
    chunk_index: int,
) -> str:
    identity = (
        f"{workspace_id}:"
        f"{document_type}:"
        f"{document_id}:"
        f"{chunk_index}"
    )

    return str(
        uuid5(
            NAMESPACE_URL,
            identity,
        )
    )


def index_document(
    *,
    workspace_id: UUID,
    document_id: UUID,
    document_type: str,
    text: str,
) -> int:
    chunks = chunk_text(text)

    if not chunks:
        return 0

    ensure_collection()

    client = get_qdrant_client()

    delete_document_vectors(
        workspace_id=workspace_id,
        document_id=document_id,
        document_type=document_type,
    )

    points: list[PointStruct] = []

    for index, chunk in enumerate(chunks):
        embedding = generate_embedding(
            chunk
        )

        point_id = _build_point_id(
            workspace_id=workspace_id,
            document_id=document_id,
            document_type=document_type,
            chunk_index=index,
        )

        points.append(
            PointStruct(
                id=point_id,
                vector=embedding,
                payload={
                    "workspace_id": str(
                        workspace_id
                    ),
                    "document_id": str(
                        document_id
                    ),
                    "document_type": document_type,
                    "chunk_index": index,
                    "text": chunk,
                },
            )
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True,
    )

    return len(points)