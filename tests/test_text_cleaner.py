
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from utils.text_cleaner import clean_resume_text


def test_text_cleaner():

    raw_text = """
    JOHN DOE


       Python Developer


    Skills:  Python,   SQL,   Machine Learning


    Experience: 2 years
    """

    cleaned_text = clean_resume_text(raw_text)

    print("\nOriginal Text:")
    print(raw_text)

    print("\nCleaned Text:")
    print(cleaned_text)

    assert "Python Developer" in cleaned_text
    assert "Python, SQL, Machine Learning" in cleaned_text

    print("\nText cleaning successful!")


if __name__ == "__main__":
    test_text_cleaner()
