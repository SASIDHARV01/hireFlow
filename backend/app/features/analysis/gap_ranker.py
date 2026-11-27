PRIORITY_SCORE = {
    "high": 3,
    "medium": 2,
    "low": 1,
}


REQUIREMENT_SCORE = {
    "required": 3,
    "preferred": 2,
    "unspecified": 1,
}


def rank_skill_gaps(
    skill_gaps: list[dict[str, str]],
) -> list[dict[str, str]]:
    return sorted(
        skill_gaps,
        key=lambda gap: (
            PRIORITY_SCORE.get(
                gap.get("priority", "low"),
                0,
            ),
            REQUIREMENT_SCORE.get(
                gap.get("requirement_level", "unspecified"),
                0,
            ),
        ),
        reverse=True,
    )


def get_top_skill_gaps(
    skill_gaps: list[dict[str, str]],
    limit: int = 3,
) -> list[dict[str, str]]:
    ranked_gaps = rank_skill_gaps(
        skill_gaps
    )

    return ranked_gaps[:limit]