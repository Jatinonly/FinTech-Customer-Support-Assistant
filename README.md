# FinBase — AI Customer Support Assistant

A financial-policy RAG application for the ARTH AI/ML Engineering assignment. It uses only the six supplied sample PDFs; it is not a real bank or financial advice service.


## Stack

- Python, FastAPI, PyMuPDF
- LangChain document objects, recursive splitter, prompt chains, structured output and in-memory message history
- all-MiniLM-L6-v2 (384-dimensional normalized embeddings); ChromaDB cosine similarity
- BM25, reciprocal rank fusion, cross-encoder/ms-marco-MiniLM-L-6-v2
- Gemini generation and contextual query rewriting; raw relevance scores and explicit abstention
- React, Vite, Tailwind CSS, shadcn-style components
- Standard Python logging with measured latency
- No streaming, Redis, Docker, multi-format ingestion or LLM answer judge, as selected.

## Repository layout

```
finbase-customer-support-assistant/
  backend/
    data/                         # Six original supplied PDFs
    app/
      main.py                    # FastAPI lifespan + routers
      config.py
      ingest.py
      routes/                    # chat, knowledge
      services/                  # parser, preprocessing, chunking, embeddings,
                                 # vector store, BM25, RRF, retriever, LLM, chat
      schemas/
      evaluation/
        evaluate.py
        test_questions.json
    requirements.txt
    .env.example
  frontend/
    src/
      components/chat/
      components/ui/
      services/
      lib/
      App.jsx
    package.json
    .env.example
  README.md
  EVALUATION_RESULTS.md          # measured retrieval and manual answer review
```

## Setup

Requirements: Python 3.11 or 3.12, Node.js 20+ (Node 22 recommended), Gemini API key, internet access on the first run (Hugging Face model downloads), adequate memory for two small Transformer models.

### Backend (Windows PowerShell)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `backend/.env` and set your own `GEMINI_API_KEY` and available Gemini model IDs. Model IDs are configurable; never commit the actual key.

```powershell
python -m app.ingest
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

On macOS/Linux use `source .venv/bin/activate` and `cp .env.example .env`.

The ingest command is optional: normal startup indexes all six PDFs if the persisted index does not match their hashes and current model/chunk configuration. First execution can take time; future starts reuse indexed vectors. No document upload is required.

### Frontend

```powershell
cd frontend
npm ci
Copy-Item .env.example .env
npm run dev
```

Open http://localhost:5173. The API is at http://localhost:8000 and Swagger at http://localhost:8000/docs.

## Environment variables

| Variable | Purpose |
|---|---|
| GEMINI_API_KEY | Required for live generation and query rewriting |
| GEMINI_MODEL / GEMINI_HELPER_MODEL | Configurable Gemini model IDs; defaults match the prior project |
| EMBEDDING_MODEL | Sentence Transformers model |
| RERANKER_MODEL | Cross-encoder model |
| RERANK_THRESHOLD | Minimum raw relevance score accepted by the reranker |
| TOP_K / CANDIDATE_K | Final context count / initial per-retriever candidates |
| CHUNK_SIZE / CHUNK_OVERLAP | Character-based prose splitting |
| FRONTEND_URL | Allowed browser origin |
| VECTOR_DIR | Optional path for the persistent ChromaDB index |
| VITE_API_BASE_URL | Frontend backend URL at build time |

## Data processing

All 152 text-based pages are supplied in data/. PyMuPDF reads actual page numbers, extracts table cells and excludes overlapping text blocks to avoid duplicate embeddings. Currency glyphs rendered as black squares and decoded as I immediately before digits are normalized to ₹ without changing amounts. The table-of-contents links are omitted; tabular rows retain column headers. Continuation rows inherit matching headers when the preceding table belongs to the same section and page proximity. FAQ records keep their question, answer, actual page span, identifiers and references. Long prose is split with overlap; complete table rows and FAQ answer blocks remain together. Every chunk retains source, page, section, clause, category and effective date. Repeated FAQs stay indexed for traceability; duplicate evidence candidates are suppressed at retrieval.

Some source policy references themselves disagree: the Personal Loan FAQ labels foreclosure as Section 4.2 while the actual rule is Section 6.2 and the fee schedule is Section 21. Citations use actual extracted section metadata; the application must not treat a printed cross-reference as authoritative location.

## Retrieval and grounded generation

Query embeddings use the same model as the index. The dense and sparse ranked lists are fused with RRF (k=60), then cross-encoder scores rerank candidates. An optional user-selected category filters both branches. Scores below the configured threshold are excluded; the score is not a probability of correctness. A retrieval threshold is only a signal, not a guarantee that the answer is present.

Gemini receives only the rewritten question and retrieved evidence. Structured claims require exact quotes and source IDs, which are validated server-side along with numeric tokens. Missing/invalid evidence triggers abstention, not a guessed answer. This validates provenance and numeric consistency, not full logical entailment: manual groundedness and correctness evaluation remain necessary. In-memory history is used only to resolve follow-up questions and is reset on restart. The original PDFs are served read-only through a whitelist.

## Evaluation

The single evaluation dataset, `backend/app/evaluation/test_questions.json`, contains 30 questions with expected answers and source evidence labels for the answerable cases. Run the standalone evaluator from `backend/`:

```bash
python -m app.evaluation.evaluate
```

The command uses the same retriever and configuration as chat. It prints ranked source references, per-question scores, and aggregate returned-chunk precision, evidence-group recall@K, and MRR@K over the 26 answerable questions. It runs independently of Gemini and the web app.

Review answer quality manually in the chat interface with Gemini configured. Check the answers against the dataset and the cited PDF pages, including whether the assistant abstains on unsupported questions. The methodology, measured retrieval scores, and pending answer review are in [EVALUATION_RESULTS.md](EVALUATION_RESULTS.md).

## API

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/health | Index readiness and Gemini configuration |
| GET | /api/documents | Six source documents and indexed chunk count |
| GET | /api/documents/{name} | View an original PDF |
| POST | /api/chat | Query FinBase with conversation ID and optional category |
| DELETE | /api/chat/{conversation_id} | Clear in-memory conversation |

```json
{"conversation_id":"session-123","question":"What is the minimum FD amount?","category":"Fixed deposits & wealth"}
```

Returns status answered or insufficient_evidence, answer, sources (including actual page, section, quotes, relevance scores), retrieved_count and latency_ms.

## Deployment and assignment deliverables

Deploy backend to a Python host that supports the necessary model disk/memory and persistent volumes. Set VECTOR_DIR to a persistent path (or pre-index during deployment and rebuild from bundled PDFs as needed). Backend start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Frontend build: `npm ci && npm run build`, publish frontend/dist. Set VITE_API_BASE_URL to backend URL, and FRONTEND_URL to frontend origin. Test the public URL and restart/re-index behavior. The public API should have rate limiting/authentication appropriate to a public demonstration; the supplied local app is not hardened for banking production. Do not upload private financial data.

Final submission requires a public GitHub repository, working deployed URL, and a maximum five-minute video. Public deployment and video require the user's hosting/key setup and recording. This source package does not claim those deliverables are already completed. A video plan is provided in VIDEO_PLAN.md.

