from math import sumprod

from app.features.ai_coach.embeddings import generate_embedding


def calculate_semantic_similarity(
    resume_text: str,
    job_description_text: str,
) -> float:
    # A dot product of normalized embeddings is their cosine similarity.
    similarity = sumprod(
        generate_embedding(resume_text),
        generate_embedding(job_description_text),
    )

    score = max(
        0.0,
        min(similarity * 100, 100.0),
    )

    return round(score, 2)
