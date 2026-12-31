from modules.resume_parser import parse_resume
from utils.text_cleaner import clean_resume_text

from modules.jd_processor import process_job_description

from modules.skill_extractor import (
    extract_job_description_info
)

from modules.embedding_engine import (
    create_resume_vector_store
)

from modules.matching_engine import calculate_match

from models.schemas import (
    JobMatchResult,
    EvaluationReport
)


def generate_recommendations(match_result):
    """Generate practical recommendations from verified match results."""
    recommendations = []

    missing_skills = match_result.missing_required_skills
    if missing_skills:
        recommendations.append(
            "Required skills not detected in the resume: "
            + ", ".join(missing_skills)
            + ". If you genuinely have these skills, add specific work or "
              "project examples showing how you used them. Do not add skills "
              "you cannot demonstrate."
        )

    missing_preferred = match_result.missing_preferred_skills
    if missing_preferred:
        recommendations.append(
            "Preferred skills not detected: "
            + ", ".join(missing_preferred)
            + ". Include them only if you have relevant experience, and "
              "support each one with a concrete example."
        )

    if match_result.experience_status == "Below required experience":
        recommendations.append(
            "The resume indicates less experience than the job requires. "
            "Present relevant employment and internship dates clearly, and "
            "highlight relevant responsibilities and outcomes. Do not "
            "inflate or combine overlapping periods."
        )
    elif match_result.experience_status == "Not stated clearly in the resume":
        recommendations.append(
            "The required experience could not be verified from the resume. "
            "If applicable, add clear employment dates (for example, Jan 2023 "
            "- Present) under a Work Experience section and state your total "
            "relevant experience accurately."
        )

    if match_result.missing_qualifications:
        recommendations.append(
            "The following job qualifications were not detected: "
            + ", ".join(match_result.missing_qualifications)
            + ". If you hold an equivalent degree or credential, write its "
              "full name and specialization clearly in the Education section."
        )

    # Evidence labels come from the matching engine. They show where a skill
    # was mentioned, not whether the candidate has a particular proficiency.
    evidence = getattr(match_result, "resume_evidence", []) or []
    project_evidence = [item for item in evidence if str(item).startswith("[Projects]")]
    skill_list_evidence = [item for item in evidence if str(item).startswith("[Skills]")]

    if project_evidence:
        recommendations.append(
            "Some matched skills appear in project descriptions. Strengthen "
            "those entries with your individual contribution, tools used, "
            "implementation details, and measurable results where available."
        )

    if skill_list_evidence:
        recommendations.append(
            "Some matched skills appear in the Skills section. Where possible, "
            "also demonstrate them in employment or project bullet points so "
            "the resume shows how you applied those skills."
        )

    if not recommendations:
        recommendations.append(
            "Your resume appears to cover the evaluated job requirements well. "
            "Keep your project descriptions and achievements specific, "
            "accurate, and measurable."
        )

    return recommendations


def evaluate_resume(resume_pdf_path: str, jd_text: str):
    """Run the complete resume and job description evaluation pipeline."""

    # 1. Parse and clean resume
    raw_resume = parse_resume(resume_pdf_path)
    cleaned_resume = clean_resume_text(raw_resume)

    # 2. Process job description
    cleaned_jd = process_job_description(jd_text)

    # 3. Extract job information using the local LLM
    job_info = extract_job_description_info(cleaned_jd)

    # 4. Create resume vector database
    vector_store = create_resume_vector_store(cleaned_resume)

    # 5. Calculate resume-job match
    match_data = calculate_match(
        resume_text=cleaned_resume,
        job_info=job_info,
        vector_store=vector_store
    )

    # Validate matching output against the existing Pydantic schema.
    match_result = JobMatchResult.model_validate(match_data)

    # 6. Generate recommendations
    recommendations = generate_recommendations(match_result)

    # 7. Generate evaluation summary
    summary = (
        f"The resume achieved an overall match score of "
        f"{match_result.overall_match_score}%. "
        f"It matched {len(match_result.matched_required_skills)} "
        f"out of {len(job_info.required_skills)} required skills. "
        f"Experience status: {match_result.experience_status}."
    )

    # 8. Return structured evaluation
    return EvaluationReport(
        job_information=job_info,
        match_result=match_result,
        recommendations=recommendations,
        summary=summary
    )
