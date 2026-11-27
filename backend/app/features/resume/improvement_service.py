from app.features.resume.bullet_extractor import (
    extract_bullets,
)
from app.features.resume.improvement_analyzer import (
    analyze_resume_bullet,
)
from app.features.resume.section_parser import (
    parse_resume_sections,
)
from app.features.resume.jd_improvement import (
    analyze_jd_alignment,
)
from app.features.resume.structured_resume import (
    build_structured_resume,
)

def analyze_resume_improvements(
    resume_text: str,
    job_description_text: str,
) -> dict[str, object]:
    sections = parse_resume_sections(
        resume_text
    )
    structured_resume = build_structured_resume(
    sections
    )
    experience_bullets = extract_bullets(
        sections.get(
            "experience",
            [],
        )
    )

    project_bullets = extract_bullets(
        sections.get(
            "projects",
            [],
        )
    )

    bullets = (
        experience_bullets
        + project_bullets
    )

    analyzed_bullets = [
        analyze_resume_bullet(bullet)
        for bullet in bullets
    ]

    weak_bullets = [
        result
        for result in analyzed_bullets
        if result["needs_improvement"]
    ]
    jd_alignment = analyze_jd_alignment(
    resume_text,
    job_description_text,
    )
    return {
    "total_bullets": len(analyzed_bullets),
    "weak_bullet_count": len(weak_bullets),
    "bullets": analyzed_bullets,
    "missing_jd_skills": jd_alignment[
        "missing_jd_skills"
    ],
    "keyword_suggestions": jd_alignment[
        "keyword_suggestions"
    ],
    "structured_resume": structured_resume,
}
