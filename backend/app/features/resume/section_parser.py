import re


SECTION_ALIASES = {
    "experience": {
        "experience",
        "work experience",
        "professional experience",
        "employment",
        "employment history",
    },
    "projects": {
        "projects",
        "personal projects",
        "academic projects",
        "project experience",
    },
    "skills": {
        "skills",
        "technical skills",
        "technologies",
        "technical expertise",
    },
    "education": {
        "education",
        "academic background",
        "academics",
    },
}


def normalize_heading(text: str) -> str:
    return re.sub(
        r"[^a-zA-Z ]",
        "",
        text,
    ).strip().lower()


def identify_section(line: str) -> str | None:
    normalized = normalize_heading(line)

    for section, aliases in SECTION_ALIASES.items():
        if normalized in aliases:
            return section

    return None


def parse_resume_sections(
    resume_text: str,
) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {
        "other": [],
    }

    current_section = "other"

    for raw_line in resume_text.splitlines():
        line = raw_line.strip()

        if not line:
            continue

        detected_section = identify_section(line)

        if detected_section:
            current_section = detected_section

            if current_section not in sections:
                sections[current_section] = []

            continue

        sections.setdefault(
            current_section,
            [],
        ).append(line)

    return sections