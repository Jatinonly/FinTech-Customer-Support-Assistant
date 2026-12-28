from hashlib import sha256
import re
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.config import CHUNK_SIZE, CHUNK_OVERLAP
from .document_loader import Record
from .preprocessing import normalize_for_match

def chunk_records(records: list[Record], size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=overlap,
        separators=["\n\n", "\n", ". ", "; ", " ", ""])
    chunks = []
    for rec in records:
        # split trailing policy bullets from the faq answer
        if rec.kind == "faq":
            parts = re.split(r"\n(?=\s*[•●])", rec.text, maxsplit=1)
            texts = [parts[0]] + (splitter.split_text(parts[1]) if len(parts)>1 else [])
        elif rec.kind in ("table", "table_fragment"):
            texts = [rec.text]
        else:
            texts = splitter.split_text(rec.text)
        for idx, text in enumerate(texts):
            if not text.strip():
                continue
            text = f"{rec.section}\n{text.strip()}"
            meta = {"source": rec.source, "page": rec.page, "end_page": rec.end_page,
                    "category": rec.category, "section": rec.section, "kind": rec.kind,
                    "clause": rec.clause, "faq_id": rec.faq_id, "effective_date": rec.effective_date,
                    "document_code": rec.document_code, "table_group": rec.table_group}
            meta["id"] = sha256(f"{rec.source}:{rec.page}:{rec.section}:{rec.faq_id}:{idx}:{text}".encode()).hexdigest()[:25]
            chunks.append(Document(page_content=text, metadata=meta))
    return list({d.metadata["id"]: d for d in chunks}.values())

def diversity_key(doc: Document) -> str:
    # ignore faq ids and references when comparing chunks
    text = normalize_for_match(doc.page_content)
    text = re.sub(r"q\d{3}:|\((?:[^()]*?)\d+\)|\[reference[^\]]+\]", "", text)
    text = re.sub(r"\b(?:[a-z]{2,8}-){2,}\d+\b", "", text)
    return doc.metadata.get("source","") + ":" + text

