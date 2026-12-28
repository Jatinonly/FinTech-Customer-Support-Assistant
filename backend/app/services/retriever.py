import logging
from time import perf_counter
from app.config import TOP_K, CANDIDATE_K, RERANK_THRESHOLD
from .bm25_retriever import BM25Retriever
from .rrf import reciprocal_rank_fusion
from .chunking import diversity_key
from .embeddings import rerank

logger = logging.getLogger(__name__)

class HybridRetriever:
    def __init__(self, store, scorer=rerank):
        self.store = store
        self.bm25 = BM25Retriever(store.documents)
        self.scorer = scorer

    def search(self, query, category=None, top_k=TOP_K, candidate_k=CANDIDATE_K,
               mode="hybrid_rerank", threshold=RERANK_THRESHOLD):
        start = perf_counter()
        dense = self.store.dense(query, candidate_k, category)
        sparse = self.bm25.search(query, candidate_k, category)
        if mode == "dense":
            ids = dense
        else:
            scores = reciprocal_rank_fusion([dense, sparse])
            ids = sorted(scores, key=scores.get, reverse=True)[:candidate_k * 2]
        candidates = [self.store.by_id[i] for i in ids]
        if mode == "hybrid_rerank" and candidates:
            scores = self.scorer(query, [d.page_content for d in candidates])
            ranked = sorted(zip(candidates, scores), key=lambda x: x[1], reverse=True)
        else:
            ranked = [(doc, None) for doc in candidates]
        result, seen = [], set()
        for doc, score in ranked:
            if score is not None and threshold is not None and score < threshold:
                continue
            key = diversity_key(doc)
            if key in seen:
                continue
            seen.add(key)
            result.append({"id": doc.metadata["id"], "text": doc.page_content,
                           **doc.metadata, "rerank_score": score})
            if len(result) >= top_k:
                break
        logger.info("Retrieval mode=%s candidates=%d returned=%d elapsed_ms=%.0f", mode, len(candidates), len(result), (perf_counter()-start)*1000)
        return result

