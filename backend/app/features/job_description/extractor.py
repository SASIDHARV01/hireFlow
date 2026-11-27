from pathlib import Path
from PIL import Image, UnidentifiedImageError
import pytesseract
from pypdf import PdfReader


class JobDescriptionExtractionError(Exception):
    pass


def extract_pdf_text(file_path: Path) -> str:
    try:
        reader = PdfReader(str(file_path))

        pages: list[str] = []

        for page in reader.pages:
            text = page.extract_text()

            if text:
                pages.append(text)

        extracted_text = "\n".join(pages).strip()

        if not extracted_text:
            raise JobDescriptionExtractionError(
                "No readable text could be extracted from the PDF."
            )

        return extracted_text

    except JobDescriptionExtractionError:
        raise

    except Exception as exc:
        raise JobDescriptionExtractionError(
            "Failed to extract text from the Job Description PDF."
        ) from exc

def extract_image_text(
    file_path: Path,
) -> str:
    try:
        with Image.open(file_path) as image:
            text = pytesseract.image_to_string(
                image
            )

        extracted_text = text.strip()

        if not extracted_text:
            raise JobDescriptionExtractionError(
                "No readable text could be extracted from the image."
            )

        return extracted_text

    except JobDescriptionExtractionError:
        raise

    except UnidentifiedImageError as exc:
        raise JobDescriptionExtractionError(
            "The uploaded file is not a valid image."
        ) from exc

    except Exception as exc:
        raise JobDescriptionExtractionError(
            "Failed to extract text from the Job Description image."
        ) from exc