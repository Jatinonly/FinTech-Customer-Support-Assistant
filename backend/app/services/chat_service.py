import logging
from threading import RLock
from time import perf_counter
from langchain_core.chat_history import InMemoryChatMessageHistory
from app.config import ABSTAIN
from . import llm_service

logger = logging.getLogger(__name__)

class ChatService:
    def __init__(self, retriever, rewrite=llm_service.rewrite, generate=llm_service.generate):
        self.retriever = retriever
        self.rewrite = rewrite
        self.generate = generate
        self.histories = {}
        self.lock = RLock()

    def chat(self, request):
        start = perf_counter()
        with self.lock:
            hist = self.histories.setdefault(request.conversation_id, InMemoryChatMessageHistory())
            if len(self.histories) > 500:
                oldest = next(iter(self.histories))
                if oldest != request.conversation_id:
                    self.histories.pop(oldest, None)
            history = list(hist.messages)
        query = self.rewrite(request.question, history) if history else request.question
        chunks = self.retriever.search(query, request.category)
        if not chunks:
            result = {"status":"insufficient_evidence", "answer":ABSTAIN, "sources":[]}
        else:
            result = llm_service.validate_answer(self.generate(query, chunks), chunks)
        with self.lock:
            hist.add_user_message(request.question)
            hist.add_ai_message(result["answer"])
            hist.messages = hist.messages[-12:]
        result["retrieved_count"] = len(chunks)
        result["latency_ms"] = round((perf_counter()-start)*1000)
        logger.info("Chat status=%s latency_ms=%s", result["status"], result["latency_ms"])
        return result

    def clear(self, conversation_id):
        with self.lock:
            self.histories.pop(conversation_id, None)

