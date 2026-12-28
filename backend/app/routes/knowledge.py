from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import FileResponse
from app.config import CATEGORIES, DATA_DIR, GEMINI_API_KEY
import pymupdf
router = APIRouter(prefix="/api")

@router.get("/health")
def health(request: Request):
    return {"ready": bool(getattr(request.app.state, "chat", None)),
            "gemini_configured": bool(GEMINI_API_KEY)}

@router.get("/documents")
def documents(request: Request):
    result = []
    for name, category in CATEGORIES.items():
        with pymupdf.open(DATA_DIR / name) as doc:
            pages = len(doc)
        result.append({"name":name,"category":category,"pages":pages})
    store = getattr(request.app.state, "store", None)
    return {"documents":result, "indexed_chunks":len(store.documents) if store else None}

@router.get("/documents/{name}")
def pdf(name: str):
    if name not in CATEGORIES:
        raise HTTPException(404, "Document not found")
    return FileResponse(DATA_DIR / name, media_type="application/pdf", content_disposition_type="inline")

