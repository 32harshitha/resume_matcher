
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from modules.resume_parser import parse_resume
from utils.text_cleaner import clean_resume_text
from modules.embedding_engine import (
    create_resume_vector_store,
    retrieve_relevant_resume_sections
)


def test_embedding_engine():

    pdf_path = (
        PROJECT_ROOT
        / "data"
        / "sample_resumes"
        / "sample_resume.pdf"
    )

    # Step 1: Extract resume text
    resume_text = parse_resume(str(pdf_path))

    # Step 2: Clean resume text
    cleaned_text = clean_resume_text(resume_text)

    # Step 3: Create FAISS vector database
    vector_store = create_resume_vector_store(cleaned_text)

    print("\nFAISS vector database created successfully!")

    # Step 4: Search for relevant resume information
    query = "Python programming and machine learning experience"

    results = retrieve_relevant_resume_sections(
        vector_store,
        query,
        k=3
    )

    print("\nRelevant Resume Sections:")
    print("=" * 40)

    for index, section in enumerate(results, start=1):
        print(f"\nSection {index}:")
        print(section)

    assert len(results) > 0

    print("\nEmbedding and FAISS test successful!")


if __name__ == "__main__":
    test_embedding_engine()
