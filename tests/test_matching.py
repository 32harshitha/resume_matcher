
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from models.schemas import JobDescriptionInfo
from modules.matching_engine import calculate_match


def test_matching_engine():

    resume_text = """
    Python Developer

    Skills:
    Python, SQL, Machine Learning, Git

    Experience:
    3 years of experience in software development.

    Education:
    Bachelor's degree in Computer Science.

    Projects:
    Developed Python applications.
    Built REST APIs using FastAPI.
    Worked with databases.
    """

    job_info = JobDescriptionInfo(
        job_title="Python Developer",

        required_skills=[
            "Python",
            "SQL",
            "Machine Learning",
            "FastAPI"
        ],

        preferred_skills=[
            "Docker",
            "AWS",
            "Git"
        ],

        minimum_years_experience=2,

        qualifications=[
            "Bachelor's degree in Computer Science"
        ],

        responsibilities=[
            "Develop Python applications",
            "Build REST APIs"
        ]
    )

    result = calculate_match(
        resume_text,
        job_info
    )

    print("\nRESUME AND JD MATCHING RESULT")
    print("=" * 45)

    print(
        "\nOverall Match Score:",
        result["overall_match_score"],
        "%"
    )

    print("\nMatched Required Skills:")
    print(result["matched_required_skills"])

    print("\nMissing Required Skills:")
    print(result["missing_required_skills"])

    print("\nMatched Preferred Skills:")
    print(result["matched_preferred_skills"])

    print("\nMissing Preferred Skills:")
    print(result["missing_preferred_skills"])

    print("\nExperience Status:")
    print(result["experience_status"])

    print("\nQualification Matches:")
    print(result["qualification_matches"])

    print("\nMissing Qualifications:")
    print(result["missing_qualifications"])

    assert result["overall_match_score"] > 0
    assert "Python" in result["matched_required_skills"]
    assert "Docker" in result["missing_preferred_skills"]

    print("\nMatching Engine Test Successful!")


if __name__ == "__main__":
    test_matching_engine()
