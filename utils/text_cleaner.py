
import re


def clean_resume_text(text: str) -> str:
    """
    Clean extracted resume text.

    Args:
        text: Raw text extracted from PDF.

    Returns:
        Cleaned resume text.
    """

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    if not text.strip():
        raise ValueError("Resume text cannot be empty.")

    # Normalize Windows and Unix line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove unwanted control characters,
    # preserving tabs and line breaks
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)

    # Remove unnecessary spaces and tabs
    text = re.sub(r"[ \t]+", " ", text)

    # Remove spaces at the beginning and end of lines
    lines = [line.strip() for line in text.split("\n")]

    text = "\n".join(lines)

    # Replace 3 or more consecutive newlines with 2
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()
