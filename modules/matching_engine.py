
import re
from datetime import datetime
from modules.embedding_engine import (
    retrieve_relevant_resume_sections
)


def normalize_text(text: str) -> str:
    """Normalize text for reliable keyword matching."""
    return re.sub(r"\s+", " ", text.lower()).strip()


# Skill aliases are deliberately explicit. Add entries when a new
# equivalent technical term is needed; avoid broad fuzzy matching.
SKILL_ALIASES = {
    "aws": ["amazon web services"],
    "amazon web services": ["aws"],
    "javascript": ["js", "ecmascript"],
    "typescript": ["ts"],
    "react": ["react.js", "reactjs"],
    "react.js": ["react", "reactjs"],
    "node.js": ["nodejs", "node"],
    "nodejs": ["node.js"],
    "postgresql": ["postgres"],
    "postgres": ["postgresql"],
    "mongodb": ["mongo"],
    "machine learning": ["ml"],
    "ml": ["machine learning"],
    "artificial intelligence": ["ai"],
    "ai": ["artificial intelligence"],
    "large language models": ["llm", "llms"],
    "llm": ["large language model", "large language models"],
    "llms": ["large language models"],
    "natural language processing": ["nlp"],
    "nlp": ["natural language processing"],
    "rest api": ["rest apis", "restful api", "restful apis"],
    "rest apis": ["rest api", "restful api", "restful apis"],
    "restful api": ["rest api", "rest apis", "restful apis"],
    "fastapi": ["fast api"],
    "fast api": ["fastapi"],
    "scikit-learn": ["sklearn", "scikit learn"],
    "sklearn": ["scikit-learn", "scikit learn"],
    "c++": ["cpp"],
    "c#": ["c sharp"],
    ".net": ["dotnet", "dot net"],
    "dotnet": [".net", "dot net"],
    "ci/cd": ["continuous integration", "continuous delivery"],
    "continuous integration": ["ci/cd"],
    "continuous delivery": ["ci/cd"],
    "postgresql database": ["postgres database"],
}


def _skill_variants(skill: str) -> list[str]:
    """Return the requested skill plus explicitly configured aliases."""
    original = str(skill).strip().lower()
    if not original:
        return []

    variants = [original]
    variants.extend(SKILL_ALIASES.get(original, []))

    # Also resolve aliases when the JD uses the alternate spelling.
    for canonical, aliases in SKILL_ALIASES.items():
        if original == canonical or original in aliases:
            variants.append(canonical)
            variants.extend(aliases)

    # Preserve order while removing duplicates.
    return list(dict.fromkeys(value for value in variants if value))


def skill_exists(skill: str, resume_text: str) -> bool:
    """
    Check for an explicit skill mention or a known equivalent spelling.

    This is still rule-based matching, not semantic understanding. An alias
    is accepted only when it is explicitly listed in SKILL_ALIASES.
    """
    if not isinstance(skill, str) or not skill.strip():
        return False

    text = normalize_text(resume_text)

    for variant in _skill_variants(skill):
        # Boundaries prevent matches inside unrelated words while still
        # allowing punctuation in names such as C++, C#, .NET and CI/CD.
        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(variant)
            + r"(?![a-z0-9])"
        )
        if re.search(pattern, text, re.IGNORECASE):
            return True

    return False


# Common resume headings used to label the context in which a skill appears.
# This is evidence classification only; it does not change the match score.
_SECTION_HEADINGS = {
    "professional experience": "Professional Experience",
    "work experience": "Professional Experience",
    "employment history": "Professional Experience",
    "work history": "Professional Experience",
    "experience": "Professional Experience",
    "internship": "Internships",
    "internships": "Internships",
    "projects": "Projects",
    "personal projects": "Projects",
    "academic projects": "Projects",
    "technical skills": "Skills",
    "skills": "Skills",
    "core skills": "Skills",
    "technical competencies": "Skills",
    "education": "Education",
    "academic qualification": "Education",
    "qualifications": "Education",
    "certifications": "Certifications",
    "licenses and certifications": "Certifications",
}


def _classify_resume_heading(line: str):
    """Return a normalized section label when a line looks like a heading."""
    heading = re.sub(r"\s+", " ", line.strip().lower().rstrip(":" )).strip()
    return _SECTION_HEADINGS.get(heading)


def extract_skill_evidence(resume_text: str, skills, max_snippets_per_skill: int = 2):
    """Find short, explicit resume lines that support each listed skill.

    Evidence is labelled by resume section so the UI/recommendations can
    distinguish professional experience, internships, projects, and skill-list
    mentions. It does not infer proficiency or verify the truth of a claim.
    """
    if not isinstance(resume_text, str) or not resume_text.strip():
        return []

    evidence = []
    current_section = "Other Resume Content"
    seen = set()
    per_skill = {}

    for raw_line in resume_text.splitlines():
        line = re.sub(r"\s+", " ", raw_line).strip(" \t•-*|")
        if not line:
            continue

        heading_label = _classify_resume_heading(line)
        if heading_label:
            current_section = heading_label
            continue

        # Avoid returning very long paragraphs as evidence cards.
        if len(line) > 320:
            line = line[:317].rstrip() + "..."

        for skill in skills:
            if not isinstance(skill, str) or not skill.strip():
                continue
            if per_skill.get(skill, 0) >= max_snippets_per_skill:
                continue
            if skill_exists(skill, line):
                item = f"[{current_section}] {skill}: {line}"
                if item not in seen:
                    evidence.append(item)
                    seen.add(item)
                    per_skill[skill] = per_skill.get(skill, 0) + 1

    return evidence
def extract_employment_section(resume_text: str):
    """
    Extract only the employment-related section of a resume.
    """

    lines = resume_text.splitlines()

    employment_headings = [
        "work experience",
        "professional experience",
        "employment history",
        "work history",
        "career experience",
        "experience"
    ]

    stop_headings = [
        "education",
        "academic qualification",
        "projects",
        "personal projects",
        "certifications",
        "technical skills",
        "skills",
        "achievements",
        "awards",
        "publications",
        "interests",
        "references",
        "summary",
        "professional summary"
    ]

    start_index = None

    for index, line in enumerate(lines):
        heading = line.strip().lower().rstrip(":").strip()

        if heading in employment_headings:
            start_index = index + 1
            break

    # No recognizable employment section found.
    if start_index is None:
        return ""

    employment_lines = []

    for line in lines[start_index:]:

        heading = line.strip().lower().rstrip(":").strip()

        if heading in stop_headings:
            break

        employment_lines.append(line)

    return "\n".join(employment_lines)

def extract_experience(resume_text: str):
    """
    Extract experience from explicit statements or employment date ranges.

    Supports:
    - 3 years of experience
    - Jan 2022 - Dec 2024
    - June 2023 - Present
    - 01/2021 - 08/2023

    Overlapping date ranges are merged to avoid double-counting.
    """

    if not isinstance(resume_text, str) or not resume_text.strip():
        return None

    # 1. First check for explicitly stated experience.
    explicit_patterns = [
        r"(\d+(?:\.\d+)?)\+?\s+years?\s+of\s+experience",
        r"experience\s*[:\-]?\s*(\d+(?:\.\d+)?)\+?\s+years?",
        r"(\d+(?:\.\d+)?)\+?\s+years?\s+experience"
    ]

    for pattern in explicit_patterns:
        match = re.search(pattern, resume_text, re.IGNORECASE)

        if match:
            return float(match.group(1))

    # 2. Recognize month-year date formats.
    month_names = (
        r"Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|"
        r"May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|"
        r"Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?"
    )

    date_pattern = (
    rf"(?:(?:{month_names})\s+\d{{4}}|"
    rf"(?:0?[1-9]|1[0-2])[/.-]\d{{4}})"
)

    # 3. Find date ranges such as Jan 2022 - Dec 2024.
    range_pattern = re.compile(
        rf"(?P<start>{date_pattern})"
        rf"\s*(?:-|–|—|to)\s*"
        rf"(?P<end>{date_pattern}|present|current|now)",
        re.IGNORECASE
    )

    def parse_date(date_text):
        """Convert supported date formats into a year and month."""

        date_text = date_text.strip()

        formats = [
            "%b %Y",
            "%B %Y",
            "%m/%Y",
            "%m-%Y",
            "%m.%Y"
        ]

        for date_format in formats:
            try:
                parsed = datetime.strptime(date_text, date_format)
                return parsed.year, parsed.month
            except ValueError:
                continue

        return None

    current_date = datetime.now()

    employment_periods = []

    employment_text = extract_employment_section(resume_text)

    for match in range_pattern.finditer(employment_text):

        start_date = parse_date(match.group("start"))

        if start_date is None:
            continue

        end_text = match.group("end").strip()

        if end_text.lower() in ["present", "current", "now"]:
            end_date = (current_date.year, current_date.month)
        else:
            end_date = parse_date(end_text)

        if end_date is None:
            continue

        start_year, start_month = start_date
        end_year, end_month = end_date

        start_total = start_year * 12 + start_month
        end_total = end_year * 12 + end_month

        # Ignore invalid date ranges.
        if end_total < start_total:
            continue

        employment_periods.append((start_total, end_total))

    # No supported date ranges found.
    if not employment_periods:
        return None

    # 4. Merge overlapping or consecutive employment periods.
    employment_periods.sort()

    merged_periods = []

    for start, end in employment_periods:

        if not merged_periods or start > merged_periods[-1][1] + 1:
            merged_periods.append([start, end])

        else:
            merged_periods[-1][1] = max(
                merged_periods[-1][1],
                end
            )

    # 5. Calculate total experience in months.
    total_months = sum(
        end - start + 1
        for start, end in merged_periods
    )

    # Convert months into years.
    return round(total_months / 12, 2)

# Qualification aliases are explicit to avoid treating unrelated degrees
# as equivalent. These aliases normalize common abbreviations and full names.
QUALIFICATION_ALIASES = {
    "bachelor of technology": "bachelor technology",
    "b tech": "bachelor technology",
    "btech": "bachelor technology",
    "bachelor technology": "bachelor technology",
    "bachelor of engineering": "bachelor engineering",
    "b e": "bachelor engineering",
    "be": "bachelor engineering",
    "bachelor engineering": "bachelor engineering",
    "bachelor of computer applications": "bachelor computer applications",
    "bca": "bachelor computer applications",
    "bachelor computer applications": "bachelor computer applications",
    "bachelor of science": "bachelor science",
    "b sc": "bachelor science",
    "bsc": "bachelor science",
    "bachelor science": "bachelor science",
    "bachelor of commerce": "bachelor commerce",
    "b com": "bachelor commerce",
    "bcom": "bachelor commerce",
    "bachelor commerce": "bachelor commerce",
    "master of technology": "master technology",
    "m tech": "master technology",
    "mtech": "master technology",
    "master technology": "master technology",
    "master of engineering": "master engineering",
    "m e": "master engineering",
    "me": "master engineering",
    "master engineering": "master engineering",
    "master of computer applications": "master computer applications",
    "mca": "master computer applications",
    "master computer applications": "master computer applications",
    "master of science": "master science",
    "m sc": "master science",
    "msc": "master science",
    "master science": "master science",
    "master of business administration": "master business administration",
    "mba": "master business administration",
    "master business administration": "master business administration",
    "bachelor degree": "bachelor",
    "bachelors degree": "bachelor",
    "bachelor": "bachelor",
    "master degree": "master",
    "masters degree": "master",
    "master": "master",
}

def _normalize_qualification_text(text: str) -> str:
    """Normalize punctuation and common degree spelling variations."""
    value = str(text or "").lower().replace("&", " and ")
    value = re.sub(r"[\u2019']", "", value)
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def _qualification_family(text: str):
    """Return a known degree family when an explicit alias is present."""
    normalized = _normalize_qualification_text(text)
    padded = f" {normalized} "

    # Prefer longer aliases first so 'bachelor of technology' is resolved
    # before the more general 'bachelor' alias.
    for alias in sorted(QUALIFICATION_ALIASES, key=len, reverse=True):
        alias_normalized = _normalize_qualification_text(alias)
        if f" {alias_normalized} " in padded:
            return QUALIFICATION_ALIASES[alias]
    return None


def _qualification_field(text: str) -> str:
    """Extract a subject/discipline following 'in', when present."""
    normalized = _normalize_qualification_text(text)
    match = re.search(r"\bin\s+(.+)$", normalized)
    if not match:
        return ""
    return match.group(1).strip()


def qualification_matches(requirement: str, resume_text: str) -> bool:
    """
    Match a qualification by exact normalized wording or a known degree alias.

    If the job requirement specifies a subject after 'in', that subject must
    also be present in the resume. A degree abbreviation alone is not enough
    to satisfy a subject-specific requirement.
    """
    if not isinstance(requirement, str) or not requirement.strip():
        return False

    req_norm = _normalize_qualification_text(requirement)
    resume_norm = _normalize_qualification_text(resume_text)

    if req_norm and req_norm in resume_norm:
        return True

    required_family = _qualification_family(requirement)
    resume_family = _qualification_family(resume_text)

    if not required_family or not resume_family:
        return False

    # Exact family match, or a generic bachelor/master requirement.
    family_match = (
        required_family == resume_family
        or (required_family == "bachelor" and resume_family.startswith("bachelor"))
        or (required_family == "master" and resume_family.startswith("master"))
    )
    if not family_match:
        return False

    required_field = _qualification_field(requirement)
    if required_field:
        return required_field in resume_norm

    return True


def calculate_match(
    resume_text: str,
    job_info,
    vector_store=None
):
    """
    Compare resume against job requirements.

    Calculates skills, experience, qualifications, weighted score breakdown,
    reasons for lost points, and relevant resume evidence.
    """
    if not isinstance(resume_text, str):
        raise TypeError("Resume text must be a string.")
    if not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    resume_normalized = normalize_text(resume_text)

    # 1. Required skill matching
    matched_required = []
    missing_required = []
    for skill in job_info.required_skills:
        if skill_exists(skill, resume_normalized):
            matched_required.append(skill)
        else:
            missing_required.append(skill)

    # 2. Preferred skill matching
    matched_preferred = []
    missing_preferred = []
    for skill in job_info.preferred_skills:
        if skill_exists(skill, resume_normalized):
            matched_preferred.append(skill)
        else:
            missing_preferred.append(skill)

    # 3. Experience matching
    candidate_experience = extract_experience(resume_text)
    required_experience = job_info.minimum_years_experience
    experience_status = "Not specified"

    if required_experience is not None:
        if candidate_experience is None:
            experience_status = "Not stated clearly in the resume"
        elif candidate_experience >= required_experience:
            experience_status = "Requirement met"
        else:
            experience_status = "Below required experience"

    # 4. Qualification matching
    qualification_matches_list = []
    missing_qualifications = []

    for qualification in job_info.qualifications:
        if qualification_matches(qualification, resume_text):
            qualification_matches_list.append(qualification)
        else:
            missing_qualifications.append(qualification)

    # 5. Category-wise score breakdown
    category_results = []
    total_weight = 0.0
    weighted_score = 0.0

    def add_category(category, configured_weight, category_score, reason):
        nonlocal total_weight, weighted_score
        category_score = max(0.0, min(100.0, float(category_score)))
        weighted_score += category_score * configured_weight
        total_weight += configured_weight
        category_results.append({
            "category": category,
            "configured_weight": configured_weight,
            "category_score": round(category_score, 2),
            "reason": reason
        })

    if job_info.required_skills:
        required_score = (
            len(matched_required) / len(job_info.required_skills)
        ) * 100
        add_category(
            "Required Skills", 50, required_score,
            f"{len(matched_required)} of {len(job_info.required_skills)} "
            "required skills were detected in the resume."
        )

    if job_info.preferred_skills:
        preferred_score = (
            len(matched_preferred) / len(job_info.preferred_skills)
        ) * 100
        add_category(
            "Preferred Skills", 15, preferred_score,
            f"{len(matched_preferred)} of {len(job_info.preferred_skills)} "
            "preferred skills were detected in the resume."
        )

    if required_experience is not None:
        if candidate_experience is not None:
            experience_score = (
                100 if candidate_experience >= required_experience
                else (candidate_experience / required_experience) * 100
            )
            add_category(
                "Experience", 20, experience_score,
                f"Resume indicates {candidate_experience} years of experience. "
                f"Job requires {required_experience} years."
            )
        else:
            category_results.append({
                "category": "Experience",
                "configured_weight": 20,
                "category_score": None,
                "reason": (
                    "Experience could not be scored because the resume "
                    "does not clearly state years of experience."
                )
            })

    if job_info.qualifications:
        qualification_score = (
            len(qualification_matches_list) / len(job_info.qualifications)
        ) * 100
        add_category(
            "Qualifications", 15, qualification_score,
            f"{len(qualification_matches_list)} of "
            f"{len(job_info.qualifications)} qualifications were detected "
            "in the resume."
        )

    # 6. Overall score and point contributions
    overall_score = weighted_score / total_weight if total_weight > 0 else 0.0
    score_breakdown = []

    for item in category_results:
        if item["category_score"] is None:
            score_breakdown.append({
                **item,
                "possible_contribution": 0.0,
                "earned_contribution": 0.0,
                "points_lost": 0.0,
                "status": "Not scored"
            })
            continue

        possible = (item["configured_weight"] / total_weight) * 100
        earned = (item["category_score"] / 100) * possible
        lost = possible - earned

        score_breakdown.append({
            **item,
            "possible_contribution": round(possible, 2),
            "earned_contribution": round(earned, 2),
            "points_lost": round(lost, 2),
            "status": (
                "Complete" if item["category_score"] == 100
                else "Partial match"
            )
        })

    # 7. Extract direct skill evidence and retrieve supporting resume context.
    # Direct evidence is labelled by section; FAISS results remain supplemental.
    all_job_skills = list(dict.fromkeys(
        list(job_info.required_skills) + list(job_info.preferred_skills)
    ))
    matched_skills = matched_required + matched_preferred
    resume_evidence = extract_skill_evidence(resume_text, matched_skills)

    if vector_store is not None:
        for skill in all_job_skills:
            sections = retrieve_relevant_resume_sections(
                vector_store,
                f"Evidence of {skill} skills and experience",
                k=1
            )
            if sections:
                for section in sections:
                    resume_evidence.append(
                        f"[Retrieved Context for {skill}] {section}"
                    )

    resume_evidence = list(dict.fromkeys(resume_evidence))

    # 8. Return complete match result
    return {
        "overall_match_score": round(overall_score, 2),
        "matched_required_skills": matched_required,
        "missing_required_skills": missing_required,
        "matched_preferred_skills": matched_preferred,
        "missing_preferred_skills": missing_preferred,
        "experience_status": experience_status,
        "qualification_matches": qualification_matches_list,
        "missing_qualifications": missing_qualifications,
        "resume_evidence": resume_evidence,
        "score_breakdown": score_breakdown
    }
