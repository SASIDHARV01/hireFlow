from app.features.resume.section_parser import (
    parse_resume_sections,
)
from app.features.resume.structured_builder import (
    rebuild_resume_from_sections,
)


def build_improved_resume_text(
    original_text: str,
) -> str:
    sections = parse_resume_sections(
        original_text
    )

    return rebuild_resume_from_sections(
        sections
    )