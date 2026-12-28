from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import os
from app.config import FRONTEND_URL
from app.routes import chat, knowledge

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app):
    if os.getenv("FINBASE_SKIP_INDEX") != "1":
        from app.services.vector_store import KnowledgeStore
        from app.services.retriever import HybridRetriever
        from app.services.chat_service import ChatService
        app.state.store = KnowledgeStore()
        app.state.chat = ChatService(HybridRetriever(app.state.store))
    yield

app = FastAPI(title="FinBase Customer Support API", version="1.0.0", lifespan=lifespan)
origins = [FRONTEND_URL.rstrip("/")]
if FRONTEND_URL in ("http://localhost:5173", "http://127.0.0.1:5173"):
    origins = ["http://localhost:5173", "http://127.0.0.1:5173"]
    
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["GET","POST","DELETE"], allow_headers=["Content-Type"])
app.include_router(chat.router)
app.include_router(knowledge.router)

