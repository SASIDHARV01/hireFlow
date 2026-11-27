import re


def normalize_job_description_text(
    text: str,
) -> str:
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    lines = [
        line.strip()
        for line in text.splitlines()
    ]

    lines = [
        line
        for line in lines
        if line
    ]

    normalized = "\n".join(lines)

    normalized = re.sub(
        r"[ \t]+",
        " ",
        normalized,
    )

    normalized = re.sub(
        r"\n{3,}",
        "\n\n",
        normalized,
    )

    return normalized.strip()