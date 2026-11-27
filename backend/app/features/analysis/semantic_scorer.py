from sentence_transformers import SentenceTransformer
from sentence_transformers.util import cos_sim


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)


def calculate_semantic_similarity(
    resume_text: str,
    job_description_text: str,
) -> float:
    resume_embedding = model.encode(
        resume_text,
        convert_to_tensor=True,
    )

    job_embedding = model.encode(
        job_description_text,
        convert_to_tensor=True,
    )

    similarity = cos_sim(
        resume_embedding,
        job_embedding,
    ).item()

    score = max(
        0.0,
        min(similarity * 100, 100.0),
    )

    return round(score, 2)