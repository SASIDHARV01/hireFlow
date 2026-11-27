from difflib import SequenceMatcher


def compare_resume_texts(
    original_text: str,
    improved_text: str,
) -> dict[str, object]:
    original_lines = [
        line.strip()
        for line in original_text.splitlines()
        if line.strip()
    ]

    improved_lines = [
        line.strip()
        for line in improved_text.splitlines()
        if line.strip()
    ]

    matcher = SequenceMatcher(
        None,
        original_lines,
        improved_lines,
    )

    changes: list[dict[str, str]] = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue

        if tag == "replace":
            original_block = original_lines[i1:i2]
            improved_block = improved_lines[j1:j2]

            max_length = max(
                len(original_block),
                len(improved_block),
            )

            for index in range(max_length):
                original = (
                    original_block[index]
                    if index < len(original_block)
                    else ""
                )

                improved = (
                    improved_block[index]
                    if index < len(improved_block)
                    else ""
                )

                changes.append(
                    {
                        "type": "modified",
                        "original": original,
                        "improved": improved,
                    }
                )

        elif tag == "delete":
            for line in original_lines[i1:i2]:
                changes.append(
                    {
                        "type": "removed",
                        "original": line,
                        "improved": "",
                    }
                )

        elif tag == "insert":
            for line in improved_lines[j1:j2]:
                changes.append(
                    {
                        "type": "added",
                        "original": "",
                        "improved": line,
                    }
                )

    return {
        "total_changes": len(changes),
        "changes": changes,
    }