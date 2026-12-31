
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from modules.jd_processor import process_job_description
from modules.skill_extractor import extract_job_description_info


def test_skill_extractor():

    raw_jd = """
    Python Developer

    Required Skills:
    Python, SQL, Machine Learning, FastAPI

    Preferred Skills:
    Docker, AWS, Git

    Experience:
    Minimum 2 years of experience.

    Qualifications:
    Bachelor's degree in Computer Science.

    Responsibilities:
    Develop Python applications.
    Build REST APIs.
    Work with databases.
    """

    # First clean the job description
    cleaned_jd = process_job_description(raw_jd)

    # Extract structured information using Ollama
    result = extract_job_description_info(cleaned_jd)

    print("\nAI SKILL EXTRACTION RESULT")
    print("=" * 40)

    print("\nJob Title:", result.job_title)

    print("\nRequired Skills:")
    for skill in result.required_skills:
        print("-", skill)

    print("\nPreferred Skills:")
    for skill in result.preferred_skills:
        print("-", skill)

    print("\nMinimum Experience:",
          result.minimum_years_experience)

    print("\nQualifications:")
    for qualification in result.qualifications:
        print("-", qualification)

    print("\nResponsibilities:")
    for responsibility in result.responsibilities:
        print("-", responsibility)

    assert result.job_title
    assert isinstance(result.required_skills, list)
    assert isinstance(result.preferred_skills, list)

    print("\nAI Skill Extraction Successful!")


if __name__ == "__main__":
    test_skill_extractor()
