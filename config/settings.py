import os
from dotenv import load_dotenv
load_dotenv()

# LLM Configuration
LLM_MODEL = "llama3.2"

# Embedding Configuration
EMBEDDING_MODEL = "nomic-embed-text"

# Ollama Configuration
OLLAMA_BASE_URL = "http://localhost:11434"

# Application Configuration
APP_NAME = "Resume Parser & JD Matcher Agent"

# Vector Database
VECTOR_DB = "FAISS"