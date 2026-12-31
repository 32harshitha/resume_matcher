
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config.settings import EMBEDDING_MODEL, OLLAMA_BASE_URL


def create_embeddings():
    """
    Initialize the Ollama embedding model.
    """

    embeddings = OllamaEmbeddings(
        model=EMBEDDING_MODEL,
        base_url=OLLAMA_BASE_URL
    )

    return embeddings


def create_resume_vector_store(resume_text: str):
    """
    Split resume text into chunks and store embeddings in FAISS.
    """

    if not isinstance(resume_text, str):
        raise TypeError("Resume text must be a string.")

    if not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    # Split resume into smaller meaningful sections
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    resume_chunks = text_splitter.split_text(resume_text)

    if not resume_chunks:
        raise ValueError("No resume chunks were generated.")

    # Initialize embedding model
    embeddings = create_embeddings()

    # Generate embeddings and store them in FAISS
    vector_store = FAISS.from_texts(
        texts=resume_chunks,
        embedding=embeddings
    )

    return vector_store


def retrieve_relevant_resume_sections(
    vector_store,
    query: str,
    k: int = 3
):
    """
    Retrieve the most relevant resume sections for a query.
    """

    if not isinstance(query, str):
        raise TypeError("Query must be a string.")

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    if k < 1:
        raise ValueError("k must be at least 1.")

    results = vector_store.similarity_search(
        query,
        k=k
    )

    return [document.page_content for document in results]
