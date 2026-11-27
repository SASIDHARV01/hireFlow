from app.features.resume.bullet_rewriter import (
    rewrite_resume_bullet,
)


SECTION_TITLES = {
    "experience": "EXPERIENCE",
    "projects": "PROJECTS",
    "skills": "SKILLS",
    "education": "EDUCATION",
    "other": "",
}


def rebuild_resume_from_sections(
    sections: dict[str, list[str]],
) -> str:
    rebuilt_parts: list[str] = []

    for section_name, lines in sections.items():
        title = SECTION_TITLES.get(
            section_name,
            section_name.upper(),
        )

        if title:
            rebuilt_parts.append(title)

        for line in lines:
            stripped = line.strip()

            if not stripped:
                continue

            if section_name in {
                "experience",
                "projects",
            }:
                bullet_prefix = ""

                if stripped.startswith(
                    ("-", "•", "●", "▪", "◦", "*")
                ):
                    bullet_prefix = "- "
                    stripped = stripped[1:].strip()

                rewritten = rewrite_resume_bullet(
                    stripped
                )

                if bullet_prefix:
                    rebuilt_parts.append(
                        f"{bullet_prefix}{rewritten}"
                    )
                else:
                    rebuilt_parts.append(
                        rewritten
                    )

            else:
                rebuilt_parts.append(
                    stripped
                )

        rebuilt_parts.append("")

    return "\n".join(
        rebuilt_parts
    ).strip()