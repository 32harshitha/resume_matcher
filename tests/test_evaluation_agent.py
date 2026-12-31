
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from modules.evaluation_agent import evaluate_resume


def test_evaluation_agent():

    pdf_path = (
        PROJECT_ROOT
        / "data"
        / "sample_resumes"
        / "sample_resume.pdf"
    )

    jd_text = """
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

    # Run complete evaluation workflow
    report = evaluate_resume(
        resume_pdf_path=str(pdf_path),
        jd_text=jd_text
    )

    print("\n" + "=" * 50)
    print("       RESUME EVALUATION REPORT")
    print("=" * 50)

    print("\nJOB TITLE:")
    print(report.job_information.job_title)

    print("\nOVERALL MATCH SCORE:")
    print(
        f"{report.match_result.overall_match_score}%"
    )

    print("\nMATCHED REQUIRED SKILLS:")
    for skill in report.match_result.matched_required_skills:
        print("-", skill)

    print("\nMISSING REQUIRED SKILLS:")
    for skill in report.match_result.missing_required_skills:
        print("-", skill)

    print("\nMATCHED PREFERRED SKILLS:")
    for skill in report.match_result.matched_preferred_skills:
        print("-", skill)

    print("\nEXPERIENCE STATUS:")
    print(report.match_result.experience_status)

    print("\nQUALIFICATION MATCHES:")
    for qualification in report.match_result.qualification_matches:
        print("-", qualification)

    print("\nRECOMMENDATIONS:")
    for recommendation in report.recommendations:
        print("-", recommendation)

    print("\nSUMMARY:")
    print(report.summary)

    # Basic validation
    assert 0 <= report.match_result.overall_match_score <= 100
    assert isinstance(report.recommendations, list)
    assert len(report.summary) > 0

    print("\n" + "=" * 50)
    print("EVALUATION AGENT TEST SUCCESSFUL!")
    print("=" * 50)


if __name__ == "__main__":
    test_evaluation_agent()
