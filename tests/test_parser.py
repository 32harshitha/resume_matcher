
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from modules.resume_parser import parse_resume
from utils.text_cleaner import clean_resume_text


PDF_PATH = PROJECT_ROOT / "data" / "sample_resumes" / "sample_resume.pdf"


def test_resume_parser():

    # Extract PDF text
    resume_text = parse_resume(str(PDF_PATH))

    # Clean extracted text
    cleaned_text = clean_resume_text(resume_text)

    print("\nResume parsing and cleaning successful!")

    print("\nCleaned Resume Content:\n")
    print(cleaned_text)

    assert len(cleaned_text) > 0


if __name__ == "__main__":
    test_resume_parser()
