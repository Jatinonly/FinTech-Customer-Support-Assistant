import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")
DATA_DIR = BASE_DIR / "data"
VECTOR_DIR = Path(os.getenv("VECTOR_DIR", str(BASE_DIR / "vector_store")))
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
GEMINI_HELPER_MODEL = os.getenv("GEMINI_HELPER_MODEL", "gemini-3.1-flash-lite-preview")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
RERANKER_MODEL = os.getenv("RERANKER_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")
RERANK_THRESHOLD = float(os.getenv("RERANK_THRESHOLD", "1.0"))
TOP_K = int(os.getenv("TOP_K", "5"))
CANDIDATE_K = int(os.getenv("CANDIDATE_K", "25"))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "950"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "120"))
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
CATEGORIES = {
    "sample_1.pdf": "Fixed deposits & wealth",
    "sample_2.pdf": "Payments & UPI",
    "sample_3.pdf": "Credit cards",
    "sample_4.pdf": "Savings & banking",
    "sample_5.pdf": "Personal loans",
    "sample_6.pdf": "KYC & security",
}
ABSTAIN = "I couldn't find sufficient information in the provided FinBase knowledge base to answer that question. Please contact FinBase customer support for clarification."

