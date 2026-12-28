import re
from rank_bm25 import BM25Okapi

def tokenize(text):
    return re.findall(r"[a-z0-9]+(?:[-.,][a-z0-9]+)*", text.lower())

class BM25Retriever:
    def __init__(self, documents):
        self.documents = documents
        self.bm25 = BM25Okapi([tokenize(d.page_content) for d in documents])

    def search(self, query, top_k=25, category=None):
        tokens = tokenize(query)
        scores = self.bm25.get_scores(tokens)
        allowed = [i for i,d in enumerate(self.documents) if not category or d.metadata["category"] == category]
        ranked = sorted(allowed, key=lambda i: scores[i], reverse=True)
        return [self.documents[i].metadata["id"] for i in ranked[:top_k] if scores[i] > 0]

