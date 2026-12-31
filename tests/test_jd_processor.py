
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from modules.jd_processor import process_job_description


def test_jd_processor():

    raw_jd = """
    Python Developer


       Required Skills:
       Python,   SQL,   Machine Learning


       Experience: 2+ years


       Responsibilities:
       Develop and maintain Python applications.
    """

    cleaned_jd = process_job_description(raw_jd)

    print("\nOriginal Job Description:")
    print(raw_jd)

    print("\nCleaned Job Description:")
    print(cleaned_jd)

    assert "Python Developer" in cleaned_jd
    assert "Python, SQL, Machine Learning" in cleaned_jd
    assert "Experience: 2+ years" in cleaned_jd

    print("\nJob description processing successful!")


if __name__ == "__main__":
    test_jd_processor()
