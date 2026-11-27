def calculate_final_match_score(
    skill_match_score: float,
    semantic_similarity_score: float,
) -> float:
    final_score = (
        skill_match_score * 0.60
        + semantic_similarity_score * 0.40
    )

    return round(final_score, 2)