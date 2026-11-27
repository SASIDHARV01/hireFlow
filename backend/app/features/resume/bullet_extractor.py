import re


BULLET_PATTERN = re.compile(
    r"^(?:[-•●▪◦*]|(?:\d+[\.\)]))\s*(.+)$"
)


def extract_bullets(
    lines: list[str],
) -> list[str]:
    bullets: list[str] = []

    for line in lines:
        match = BULLET_PATTERN.match(
            line.strip()
        )

        if match:
            bullet = match.group(1).strip()

            if bullet:
                bullets.append(bullet)

    return bullets