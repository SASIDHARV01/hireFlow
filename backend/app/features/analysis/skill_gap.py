from app.features.analysis.requirement_classifier import (
    classify_requirement_level,
)
from app.features.analysis.recommendation_builder import (
    build_gap_reason,
    get_learning_recommendation,
)

SKILL_CATEGORIES = {
    "python": "programming",
    "java": "programming",
    "javascript": "programming",
    "typescript": "programming",

    "react": "frontend",
    "next.js": "frontend",
    "html": "frontend",
    "css": "frontend",
    "tailwind": "frontend",

    "fastapi": "backend",
    "django": "backend",
    "flask": "backend",
    "spring boot": "backend",
    "node.js": "backend",

    "postgresql": "database",
    "mysql": "database",
    "mongodb": "database",
    "redis": "database",

    "docker": "devops",
    "kubernetes": "devops",
    "ci/cd": "devops",
    "linux": "devops",

    "aws": "cloud",
    "azure": "cloud",
    "gcp": "cloud",

    "machine learning": "ai_ml",
    "deep learning": "ai_ml",
    "nlp": "ai_ml",
    "computer vision": "ai_ml",
    "pytorch": "ai_ml",
    "tensorflow": "ai_ml",
    "scikit-learn": "ai_ml",

    "git": "tools",
    "github": "tools",

    "qdrant": "vector_database",
    "rag": "ai_ml",
    "langchain": "ai_ml",
}


def get_skill_category(skill: str) -> str:
    return SKILL_CATEGORIES.get(
        skill.lower(),
        "other",
    )


HIGH_PRIORITY_SKILLS = {
    "python",
    "java",
    "javascript",
    "typescript",
    "react",
    "fastapi",
    "django",
    "spring boot",
    "node.js",
    "postgresql",
    "mysql",
    "docker",
    "aws",
}


MEDIUM_PRIORITY_SKILLS = {
    "redis",
    "mongodb",
    "kubernetes",
    "azure",
    "gcp",
    "git",
    "github",
    "ci/cd",
}


def get_skill_priority(
    skill: str,
    requirement_level: str,
) -> str:
    if requirement_level == "required":
        return "high"

    if requirement_level == "preferred":
        return "medium"

    normalized_skill = skill.lower()

    if normalized_skill in HIGH_PRIORITY_SKILLS:
        return "medium"

    if normalized_skill in MEDIUM_PRIORITY_SKILLS:
        return "low"

    return "low"


def build_skill_gaps(
    missing_skills: list[str],
    job_description_text: str,
) -> list[dict[str, str]]:
    gaps: list[dict[str, str]] = []

    for skill in missing_skills:
        requirement_level = classify_requirement_level(
            job_description_text,
            skill,
        )

        priority = get_skill_priority(
            skill,
            requirement_level,
        )

        gaps.append(
    {
        "skill": skill,
        "category": get_skill_category(skill),
        "priority": priority,
        "requirement_level": requirement_level,
        "reason": build_gap_reason(
            skill,
            requirement_level,
        ),
        "recommendation": get_learning_recommendation(
            skill
            ),
        }
    )

    return gaps