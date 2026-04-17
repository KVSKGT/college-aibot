"""FastAPI application — VNR VJIET AI College Assistant."""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import UI_DIR, FAISS_INDEX_PATH, CHUNKS_META_PATH
from app.models import QueryRequest, QueryResponse
from app.rag.pipeline import run_pipeline
from app.ingestion.embedder import load_index
from app.admin.routes import router as admin_router, set_index_refs

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(name)-28s │ %(levelname)-7s │ %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# ── Global state (loaded at startup) ────────────────────────────────────
_index = None
_chunks_meta = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load FAISS index and models into memory on startup."""
    global _index, _chunks_meta
    import os

    if not os.path.exists(FAISS_INDEX_PATH) or not os.path.exists(CHUNKS_META_PATH):
        logger.error("FAISS index or chunks metadata not found!")
        logger.error(f"  Expected: {FAISS_INDEX_PATH}")
        logger.error(f"  Expected: {CHUNKS_META_PATH}")
        logger.error("  Run: python build_index.py")
    else:
        _index, _chunks_meta = load_index()
        set_index_refs(_index, _chunks_meta)
        logger.info(f"✅ Loaded {len(_chunks_meta)} chunks into memory")

    yield
    logger.info("Shutting down...")


# ── FastAPI app ─────────────────────────────────────────────────────────
app = FastAPI(
    title="VNR VJIET AI Assistant",
    description="RAG-powered college assistant for VNR Vignana Jyothi Institute of Engineering and Technology",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Admin routes
app.include_router(admin_router)


# ── Endpoints ───────────────────────────────────────────────────────────
@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "index_loaded": _index is not None,
        "chunks_count": len(_chunks_meta) if _chunks_meta else 0,
    }


@app.post("/api/chat", response_model=QueryResponse)
async def chat(request: QueryRequest):
    """Main chat endpoint — runs the full RAG pipeline."""
    if _index is None or _chunks_meta is None:
        return QueryResponse(
            answer="The knowledge base is not loaded yet. Please run `python build_index.py` first.",
            sources=[],
        )

    history = [{"role": m.role, "content": m.content} for m in request.conversation_history]

    response = run_pipeline(
        query=request.question,
        index=_index,
        chunks_meta=_chunks_meta,
        conversation_history=history if history else None,
        category_filter=request.category_filter,
    )
    return response


@app.get("/api/categories")
async def get_categories():
    """Return available category filters based on loaded chunks."""
    if not _chunks_meta:
        return {"categories": []}

    cats = sorted(set(c.get("category", "general") for c in _chunks_meta))
    return {"categories": cats}


# ── Serve the chat UI ───────────────────────────────────────────────────
app.mount("/static", StaticFiles(directory=str(UI_DIR)), name="static")


@app.get("/")
async def serve_ui():
    """Serve the main chat interface."""
    return FileResponse(str(UI_DIR / "index.html"))
