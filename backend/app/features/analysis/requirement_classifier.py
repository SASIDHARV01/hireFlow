import re


REQUIRED_PATTERNS = [
    r"\brequired\b",
    r"\bmust have\b",
    r"\bmandatory\b",
    r"\bstrong experience\b",
    r"\bproficient in\b",
    r"\bexpertise in\b",
    r"\bhands[- ]on experience\b",
]

PREFERRED_PATTERNS = [
    r"\bpreferred\b",
    r"\bnice to have\b",
    r"\bgood to have\b",
    r"\bbonus\b",
    r"\ba plus\b",
    r"\bplus\b",
    r"\badvantage\b",
]


def _normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def _get_skill_context(
    text: str,
    skill: str,
    window: int = 120,
) -> str:
    normalized_text = _normalize_text(text)
    normalized_skill = skill.lower()

    index = normalized_text.find(normalized_skill)

    if index == -1:
        return ""

    start = max(
        0,
        index - window,
    )

    end = min(
        len(normalized_text),
        index + len(normalized_skill) + window,
    )

    return normalized_text[start:end]


def classify_requirement_level(
    job_description_text: str,
    skill: str,
) -> str:
    context = _get_skill_context(
        job_description_text,
        skill,
    )

    if not context:
        return "unspecified"

    for pattern in REQUIRED_PATTERNS:
        if re.search(pattern, context):
            return "required"

    for pattern in PREFERRED_PATTERNS:
        if re.search(pattern, context):
            return "preferred"

    return "unspecified"