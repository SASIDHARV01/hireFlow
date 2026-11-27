def calculate_skill_match_score(
    matched_skills: list[str],
    job_description_skills: list[str],
) -> float:
    if not job_description_skills:
        return 0.0

    score = (
        len(matched_skills)
        / len(job_description_skills)
    ) * 100

    return round(score, 2)