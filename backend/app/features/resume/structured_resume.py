from typing import TypedDict


class ResumeSection(TypedDict):
    name: str
    lines: list[str]


def build_structured_resume(
    sections: dict[str, list[str]],
) -> list[ResumeSection]:
    structured: list[ResumeSection] = []

    for name, lines in sections.items():
        structured.append(
            {
                "name": name,
                "lines": lines,
            }
        )

    return structured