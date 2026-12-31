
from pathlib import Path
from pypdf import PdfReader


def parse_resume(pdf_path: str) -> str:
    """
    Extract text from a PDF resume.

    Args:
        pdf_path: Path to the resume PDF.

    Returns:
        Extracted text from all PDF pages.
    """

    file_path = Path(pdf_path)

    # Check whether the file exists
    if not file_path.exists():
        raise FileNotFoundError(
            f"Resume file not found: {pdf_path}"
        )

    # Check whether it is a PDF
    if file_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF resumes are supported.")

    try:
        reader = PdfReader(str(file_path))

        if reader.is_encrypted:
            raise ValueError("The PDF is encrypted or password protected.")

        extracted_text = []

        # Extract text from every page
        for page_number, page in enumerate(reader.pages, start=1):
            page_text = page.extract_text()

            if page_text:
                extracted_text.append(page_text)

        # Combine all pages
        resume_text = "\n".join(extracted_text).strip()

        if not resume_text:
            raise ValueError(
                "No readable text found. The PDF may be scanned or image-based."
            )

        return resume_text

    except ValueError:
        raise
    except Exception as error:
        raise RuntimeError(
            f"Error while parsing resume: {error}"
        ) from error
