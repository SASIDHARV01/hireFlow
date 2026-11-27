def build_strengths(
    matched_skills: list[str],
) -> str:
    if not matched_skills:
        return (
            "No strong skill overlap was detected between "
            "the resume and the job description."
        )

    skills = ", ".join(matched_skills)

    return (
        "Strong alignment was found in the following skills: "
        f"{skills}."
    )


def build_weaknesses(
    missing_skills: list[str],
) -> str:
    if not missing_skills:
        return (
            "No major skill gaps were detected for the "
            "identified job requirements."
        )

    skills = ", ".join(missing_skills)

    return (
        "The resume is missing or does not clearly demonstrate "
        f"the following skills: {skills}."
    )