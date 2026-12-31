
import json

from langchain_ollama import ChatOllama

from config.settings import LLM_MODEL, OLLAMA_BASE_URL
from models.schemas import JobDescriptionInfo


def extract_job_description_info(jd_text: str) -> JobDescriptionInfo:

    if not isinstance(jd_text, str):
        raise TypeError("Job description must be a string.")

    if not jd_text.strip():
        raise ValueError("Job description cannot be empty.")

    llm = ChatOllama(
        model=LLM_MODEL,
        base_url=OLLAMA_BASE_URL,
        temperature=0,
        format="json"
    )

    prompt = f"""
You are an expert job description extraction agent.

Extract information from the following job description.

Return only valid JSON using these fields:

{{
    "job_title": "Python Developer",
    "required_skills": ["Python", "SQL"],
    "preferred_skills": ["AWS", "Docker"],
    "minimum_years_experience": 2,
    "qualifications": ["Bachelor's degree"],
    "responsibilities": ["Develop applications"]
}}

Rules:
- Extract only information present in the JD.
- Do not invent skills.
- Use null if experience is not specified.
- Use "Not specified" if the job title is unclear.
- Use empty lists for missing list fields.
- Return JSON only.

JOB DESCRIPTION:
{jd_text}
"""

    try:
        response = llm.invoke(prompt)

        result = json.loads(response.content)

        job_info = JobDescriptionInfo.model_validate(result)

        return job_info

    except json.JSONDecodeError as error:
        raise ValueError("AI returned invalid JSON.") from error

    except Exception as error:
        raise RuntimeError(
            f"Job description extraction failed: {error}"
        ) from error
