def chunk_text(
    text: str,
    *,
    chunk_size: int = 800,
    overlap: int = 120,
) -> list[str]:
    cleaned = text.strip()

    if not cleaned:
        return []

    if chunk_size <= 0:
        raise ValueError(
            "chunk_size must be greater than zero"
        )

    if overlap < 0:
        raise ValueError(
            "overlap cannot be negative"
        )

    if overlap >= chunk_size:
        raise ValueError(
            "overlap must be smaller than chunk_size"
        )

    chunks: list[str] = []

    start = 0

    while start < len(cleaned):
        end = min(
            start + chunk_size,
            len(cleaned),
        )

        chunk = cleaned[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end == len(cleaned):
            break

        start = end - overlap

    return chunks