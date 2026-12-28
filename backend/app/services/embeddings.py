from functools import lru_cache
from app.config import EMBEDDING_MODEL, RERANKER_MODEL

@lru_cache(maxsize=1)
def embedding_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(EMBEDDING_MODEL)

def embed_texts(texts: list[str]) -> list[list[float]]:
    return embedding_model().encode(texts, batch_size=64, normalize_embeddings=True,
                                    show_progress_bar=False).tolist()

@lru_cache(maxsize=1)
def reranker_model():
    from sentence_transformers import CrossEncoder
    return CrossEncoder(RERANKER_MODEL, max_length=512)

def rerank(query: str, texts: list[str]) -> list[float]:
    return [float(score) for score in reranker_model().predict([[query, t] for t in texts], batch_size=16,
                      show_progress_bar=False)]

