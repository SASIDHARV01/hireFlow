from pathlib import Path

from docx import Document
from pypdf import PdfReader


class ResumeExtractionError(Exception):
    pass


def extract_pdf_text(file_path: Path) -> str:
    try:
        reader = PdfReader(str(file_path))

        pages: list[str] = []

        for page in reader.pages:
            text = page.extract_text()

            if text:
                pages.append(text)

        return "\n".join(pages).strip()

    except Exception as exc:
        raise ResumeExtractionError(
            "Failed to extract text from PDF."
        ) from exc


def extract_docx_text(file_path: Path) -> str:
    try:
        document = Document(str(file_path))

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        return "\n".join(paragraphs).strip()

    except Exception as exc:
        raise ResumeExtractionError(
            "Failed to extract text from DOCX."
        ) from exc


def extract_resume_text(file_path: Path) -> str:
    extension = file_path.suffix.lower()

    if extension == ".pdf":
        return extract_pdf_text(file_path)

    if extension == ".docx":
        return extract_docx_text(file_path)

    raise ResumeExtractionError(
        "Unsupported resume format."
    )