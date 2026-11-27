from app.features.analysis.skill_extractor import (
    extract_skills,
)


def find_missing_jd_skills(
    resume_text: str,
    job_description_text: str,
) -> list[str]:
    resume_skills = set(
        extract_skills(resume_text)
    )

    jd_skills = set(
        extract_skills(job_description_text)
    )

    missing_skills = sorted(
        jd_skills - resume_skills
    )

    return missing_skills

def build_keyword_suggestions(
    missing_skills: list[str],
) -> list[dict[str, str]]:
    suggestions: list[dict[str, str]] = []

    for skill in missing_skills:
        suggestions.append(
            {
                "skill": skill,
                "suggestion": (
                    f"Consider adding evidence of {skill} "
                    "if you genuinely have experience using it."
                ),
            }
        )

    return suggestions

def analyze_jd_alignment(
    resume_text: str,
    job_description_text: str,
) -> dict[str, object]:
    missing_skills = find_missing_jd_skills(
        resume_text,
        job_description_text,
    )

    suggestions = build_keyword_suggestions(
        missing_skills
    )

    return {
        "missing_jd_skills": missing_skills,
        "keyword_suggestions": suggestions,
    }