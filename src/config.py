import os
from dotenv import load_dotenv

load_dotenv()

#API Key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

MODEL_SMART = "llama-3.3-70b-versatile"   # For complex reasoning: explain, review, modernize
MODEL_FAST = "llama-3.1-8b-instant"       # For quick tasks: summarization, routing decisions

# Vector DB settings
CHROMA_DIR = "./chroma_db"
COLLECTION_NAME = "legacy_patterns"

# Embedding model
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Retrieval settings
TOP_K = 3 


def validate_config():
    if not GROQ_API_KEY or GROQ_API_KEY == "your_groq_api_key_here":
        raise ValueError(
            "\n\nMissing GROQ_API_KEY.\n"
            "1. Sign up (free, no credit card) at https://console.groq.com\n"
            "2. Create an API key\n"
            "3. Copy .env and paste your key there\n"
        )
