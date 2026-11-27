def compare_skills(
    resume_skills: list[str],
    job_description_skills: list[str],
) -> tuple[list[str], list[str]]:
    resume_set = set(resume_skills)
    jd_set = set(job_description_skills)

    matched_skills = sorted(
        resume_set & jd_set
    )

    missing_skills = sorted(
        jd_set - resume_set
    )

    return matched_skills, missing_skills