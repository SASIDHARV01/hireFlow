import re
from app.features.resume.bullet_rewriter import (
    rewrite_resume_bullet,
)


WEAK_VERBS = {
    "worked",
    "helped",
    "did",
    "made",
    "used",
    "handled",
    "responsible",
    "involved",
}


STRONG_VERBS = {
    "built",
    "developed",
    "implemented",
    "designed",
    "optimized",
    "automated",
    "improved",
    "reduced",
    "increased",
    "created",
    "deployed",
    "integrated",
}


def has_metric(text: str) -> bool:
    metric_patterns = [
        r"\b\d+%",
        r"\b\d+\+",
        r"\b\d+\b",
        r"\$\d+",
    ]

    return any(
        re.search(pattern, text)
        for pattern in metric_patterns
    )


def starts_with_weak_verb(text: str) -> bool:
    words = text.lower().strip().split()

    if not words:
        return False

    return words[0] in WEAK_VERBS


def starts_with_strong_verb(text: str) -> bool:
    words = text.lower().strip().split()

    if not words:
        return False

    return words[0] in STRONG_VERBS


def analyze_resume_bullet(
    bullet: str,
) -> dict[str, object]:
    issues: list[str] = []

    if len(bullet.split()) < 6:
        issues.append(
            "Bullet is too short and may lack useful detail."
        )

    if starts_with_weak_verb(bullet):
        issues.append(
            "Bullet starts with a weak or generic action verb."
        )

    if not starts_with_strong_verb(bullet):
        issues.append(
            "Consider starting with a stronger action verb."
        )

    if not has_metric(bullet):
        issues.append(
            "No measurable impact or result was detected."
        )
    suggested_rewrite = None

    if issues:
        suggested_rewrite = rewrite_resume_bullet(
            bullet
        )

    return {
    "bullet": bullet,
    "issues": issues,
    "needs_improvement": len(issues) > 0,
    "suggested_rewrite": suggested_rewrite,
}