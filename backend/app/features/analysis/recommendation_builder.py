LEARNING_RECOMMENDATIONS = {
    "aws": (
        "Learn AWS fundamentals with focus on EC2, S3, IAM, "
        "deployment and basic cloud architecture."
    ),
    "docker": (
        "Practice containerizing backend applications, writing "
        "Dockerfiles and using Docker Compose."
    ),
    "kubernetes": (
        "Learn Kubernetes fundamentals including pods, deployments, "
        "services and configuration."
    ),
    "redis": (
        "Learn Redis fundamentals including caching, key-value storage "
        "and common backend use cases."
    ),
    "postgresql": (
        "Strengthen PostgreSQL skills including schema design, joins, "
        "indexes and query optimization."
    ),
    "fastapi": (
        "Build REST APIs using FastAPI with validation, dependency "
        "injection, authentication and database integration."
    ),
    "react": (
        "Practice React fundamentals including components, hooks, "
        "state management and API integration."
    ),
    "python": (
        "Strengthen Python fundamentals, object-oriented programming, "
        "error handling and backend development patterns."
    ),
}


def get_learning_recommendation(
    skill: str,
) -> str:
    return LEARNING_RECOMMENDATIONS.get(
        skill.lower(),
        f"Build practical knowledge and hands-on experience with {skill}.",
    )


def build_gap_reason(
    skill: str,
    requirement_level: str,
) -> str:
    if requirement_level == "required":
        return (
            f"{skill} is required in the job description "
            "but was not detected in the resume."
        )

    if requirement_level == "preferred":
        return (
            f"{skill} is preferred by the employer and "
            "could improve the candidate's fit."
        )

    return (
        f"{skill} appears in the job description but "
        "was not detected in the resume."
    )