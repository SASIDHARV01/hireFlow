import re


KNOWN_SKILLS = {
    "python",
    "java",
    "javascript",
    "typescript",
    "react",
    "next.js",
    "node.js",
    "fastapi",
    "django",
    "flask",
    "spring boot",
    "postgresql",
    "mysql",
    "mongodb",
    "redis",
    "docker",
    "kubernetes",
    "aws",
    "azure",
    "gcp",
    "git",
    "github",
    "rest api",
    "graphql",
    "sql",
    "html",
    "css",
    "tailwind",
    "pandas",
    "numpy",
    "scikit-learn",
    "tensorflow",
    "pytorch",
    "machine learning",
    "deep learning",
    "nlp",
    "computer vision",
    "rag",
    "qdrant",
    "langchain",
    "linux",
    "ci/cd",
}


def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def extract_skills(
    text: str,
) -> list[str]:
    normalized_text = normalize_text(text)

    found_skills: list[str] = []

    for skill in KNOWN_SKILLS:
        if skill in normalized_text:
            found_skills.append(skill)

    return sorted(found_skills)