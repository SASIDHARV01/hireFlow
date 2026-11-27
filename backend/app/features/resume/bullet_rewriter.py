import re


WEAK_TO_STRONG_VERBS = {
    "worked": "Developed",
    "helped": "Supported",
    "did": "Completed",
    "made": "Built",
    "used": "Applied",
    "handled": "Managed",
    "responsible": "Managed",
    "involved": "Contributed",
}


def rewrite_resume_bullet(
    bullet: str,
) -> str:
    cleaned = bullet.strip()

    if not cleaned:
        return cleaned

    replacements = {
        r"^worked on\b": "Developed",
        r"^helped with\b": "Supported",
        r"^made\b": "Built",
        r"^used\b": "Applied",
        r"^handled\b": "Managed",
        r"^was responsible for\b": "Managed",
        r"^responsible for\b": "Managed",
        r"^involved in\b": "Contributed to",
    }

    rewritten = cleaned

    for pattern, replacement in replacements.items():
        if re.search(
            pattern,
            rewritten,
            flags=re.IGNORECASE,
        ):
            rewritten = re.sub(
                pattern,
                replacement,
                rewritten,
                count=1,
                flags=re.IGNORECASE,
            )
            break

    if rewritten and rewritten[-1] not in ".!?":
        rewritten += "."

    return rewritten