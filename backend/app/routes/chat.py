from fastapi import APIRouter, HTTPException, Request
from app.schemas.chat_schema import ChatRequest, ChatResponse
from app.config import GEMINI_API_KEY
import logging
router = APIRouter(prefix="/api")
logger = logging.getLogger(__name__)

@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request):
    if not getattr(request.app.state, "chat", None):
        raise HTTPException(503, "Knowledge base is not ready. Check server startup and configuration.")
    if not GEMINI_API_KEY:
        raise HTTPException(503, "Configure GEMINI_API_KEY in backend/.env and restart the backend to generate answers.")
    try:
        return request.app.state.chat.chat(payload)
    except Exception:
        logger.exception("Chat request failed")
        raise HTTPException(503, "The answer service is unavailable. Check Gemini configuration or try again later.")

@router.delete("/chat/{conversation_id}")
def clear(conversation_id: str, request: Request):
    service = getattr(request.app.state, "chat", None)
    if service:
        service.clear(conversation_id)
    return {"cleared": True}

