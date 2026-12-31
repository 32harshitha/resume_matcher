
import re


def process_job_description(jd_text: str) -> str:
    """
    Validate and clean the job description text.

    Args:
        jd_text: Raw job description entered by the user.

    Returns:
        Cleaned job description text.
    """

    # Validate input type
    if not isinstance(jd_text, str):
        raise TypeError("Job description must be a string.")

    # Check whether input is empty
    if not jd_text.strip():
        raise ValueError("Job description cannot be empty.")

    # Normalize line endings
    jd_text = jd_text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove unwanted control characters
    jd_text = re.sub(
        r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]",
        "",
        jd_text
    )

    # Remove unnecessary spaces and tabs
    jd_text = re.sub(r"[ \t]+", " ", jd_text)

    # Remove spaces at the beginning and end of each line
    lines = [line.strip() for line in jd_text.split("\n")]

    jd_text = "\n".join(lines)

    # Remove excessive blank lines
    jd_text = re.sub(r"\n{3,}", "\n\n", jd_text)

    return jd_text.strip()
