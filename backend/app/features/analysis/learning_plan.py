DEFAULT_DURATION_BY_PRIORITY = {
    "high": 7,
    "medium": 5,
    "low": 3,
}


def build_learning_plan(
    top_skill_gaps: list[dict[str, str]],
) -> list[dict[str, str | int]]:
    plan: list[dict[str, str | int]] = []

    for index, gap in enumerate(top_skill_gaps, start=1):
        priority = gap.get("priority", "low")
        skill = gap.get("skill", "unknown")
        recommendation = gap.get(
            "recommendation",
            f"Build practical knowledge in {skill}.",
        )

        plan.append(
            {
                "order": index,
                "skill": skill,
                "priority": priority,
                "estimated_days": DEFAULT_DURATION_BY_PRIORITY.get(
                    priority,
                    3,
                ),
                "goal": recommendation,
            }
        )

    return plan