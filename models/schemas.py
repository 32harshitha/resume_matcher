
from typing import List, Optional,Dict,Any
from pydantic import BaseModel, Field


class JobDescriptionInfo(BaseModel):
    job_title: str = Field(
        description="Title of the job"
    )

    required_skills: List[str] = Field(
        default_factory=list,
        description="Skills explicitly required for the job"
    )

    preferred_skills: List[str] = Field(
        default_factory=list,
        description="Skills mentioned as preferred or desirable"
    )

    minimum_years_experience: Optional[float] = Field(
        default=None,
        description="Minimum years of experience required, if specified"
    )

    qualifications: List[str] = Field(
        default_factory=list,
        description="Educational or professional qualifications"
    )

    responsibilities: List[str] = Field(
        default_factory=list,
        description="Main responsibilities of the job"
    )
    
class JobMatchResult(BaseModel):

    overall_match_score: float

    matched_required_skills: List[str] = Field(
        default_factory=list
    )

    missing_required_skills: List[str] = Field(
        default_factory=list
    )

    matched_preferred_skills: List[str] = Field(
        default_factory=list
    )

    missing_preferred_skills: List[str] = Field(
        default_factory=list
    )

    experience_status: str

    qualification_matches: List[str] = Field(
        default_factory=list
    )

    missing_qualifications: List[str] = Field(
        default_factory=list
    )

    resume_evidence: List[str] = Field(
        default_factory=list
    )
    score_breakdown: List[Dict[str, Any]] = Field(
        default_factory=list
    )

class EvaluationReport(BaseModel):

    job_information: JobDescriptionInfo

    match_result: JobMatchResult

    recommendations: List[str] = Field(
        default_factory=list
    )

    summary: str
