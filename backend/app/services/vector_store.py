import hashlib
import json
import logging
from pathlib import Path
from langchain_core.documents import Document
from app.config import CATEGORIES, DATA_DIR, VECTOR_DIR, EMBEDDING_MODEL, CHUNK_SIZE, CHUNK_OVERLAP
from .document_loader import load_document
from .chunking import chunk_records
from .embeddings import embed_texts

logger = logging.getLogger(__name__)
PIPELINE_VERSION = "finbase-v1.0"

def fingerprint(data_dir: Path = DATA_DIR) -> str:
    files = []
    for name in CATEGORIES:
        path = data_dir / name
        if not path.is_file():
            raise FileNotFoundError(f"Missing knowledge base file: {name}")
        files.append((name, hashlib.sha256(path.read_bytes()).hexdigest()))
    return hashlib.sha256(json.dumps([PIPELINE_VERSION, EMBEDDING_MODEL, CHUNK_SIZE, CHUNK_OVERLAP, files]).encode()).hexdigest()

def build_documents(data_dir: Path = DATA_DIR) -> list[Document]:
    return [d for filename, cat in CATEGORIES.items()
            for d in chunk_records(load_document(data_dir / filename, cat))]

class KnowledgeStore:
    def __init__(self, data_dir=DATA_DIR, vector_dir=VECTOR_DIR, embedder=embed_texts):
        import chromadb
        self.embedder = embedder
        self.client = chromadb.PersistentClient(path=str(vector_dir))
        key = fingerprint(data_dir)
        name = "finbase_" + key[:20]
        self.collection = self.client.get_or_create_collection(name, metadata={"hnsw:space": "cosine"})
        expected = Path(vector_dir) / (name + ".json")
        ready = False
        if expected.exists():
            try:
                ready = json.loads(expected.read_text())["chunks"] == self.collection.count() and self.collection.count() > 0
            except (ValueError, KeyError):
                pass
        if not ready:
            documents = build_documents(data_dir)
            for start in range(0, len(documents), 64):
                batch = documents[start:start+64]
                self.collection.upsert(ids=[d.metadata["id"] for d in batch],
                    documents=[d.page_content for d in batch],
                    embeddings=embedder([d.page_content for d in batch]),
                    metadatas=[d.metadata for d in batch])
            if self.collection.count() != len(documents):
                raise RuntimeError("Index record count mismatch")
            expected.write_text(json.dumps({"chunks": len(documents), "fingerprint": key}))
        raw = self.collection.get(include=["documents", "metadatas"])
        self.documents = [Document(page_content=t, metadata=m) for t,m in zip(raw["documents"], raw["metadatas"])]
        self.by_id = {d.metadata["id"]: d for d in self.documents}
        logger.info("Knowledge base ready: %s chunks", len(self.documents))

    def dense(self, query: str, k: int, category: str | None = None) -> list[str]:
        args = {"query_embeddings": self.embedder([query]), "n_results": min(k, self.collection.count()), "include": ["distances"]}
        if category:
            args["where"] = {"category": category}
        return self.collection.query(**args)["ids"][0]

