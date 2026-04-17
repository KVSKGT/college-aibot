"""FAISS retrieval with optional category filtering."""
import logging
import numpy as np
from sentence_transformers import SentenceTransformer
from app.config import EMBEDDING_MODEL, TOP_K_RETRIEVAL

logger = logging.getLogger(__name__)

_model = None


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


def retrieve(query: str, index, chunks_meta: list[dict],
             k: int = TOP_K_RETRIEVAL,
             category_filter: str | None = None) -> list[dict]:
    """Retrieve top-k relevant chunks from FAISS.

    Returns list of dicts: {text, source, source_type, category, score}
    """
    model = _get_model()
    query_embedding = model.encode([query], normalize_embeddings=True)
    query_embedding = np.array(query_embedding, dtype="float32")

    # If filtering by category, we fetch more to compensate for filtered-out results
    fetch_k = k * 3 if category_filter else k

    distances, indices = index.search(query_embedding, min(fetch_k, index.ntotal))

    results = []
    for score, idx in zip(distances[0], indices[0]):
        if idx < 0 or idx >= len(chunks_meta):
            continue

        chunk = chunks_meta[idx]

        # Apply category filter if specified
        if category_filter and chunk.get("category", "general") != category_filter:
            continue

        results.append({
            "text": chunk["text"],
            "source": chunk.get("source", ""),
            "source_type": chunk.get("source_type", ""),
            "category": chunk.get("category", "general"),
            "score": float(score),
        })

        if len(results) >= k:
            break

    logger.info(f"Retrieved {len(results)} chunks for query: '{query[:60]}...'")
    return results


import re

def rerank(original_query: str, search_query: str, results: list[dict], top_n: int = 5) -> list[dict]:
    """Simple re-ranking based on keyword overlap + embedding score.

    Uses the original target query to guarantee that exact matches for user intent 
    (like 'placements' or 'fee') are heavily boosted above generic semantic matches.
    """
    # Keywords that indicate "data-rich" chunks (highest priority)
    DATA_KEYWORDS = ["lpa", "salary", "offers", "recruiter", "google", "microsoft", "amazon", "statistics", "highest", "average"]
    # Keywords that indicate "institutional boilerplate" (lowest priority)
    NOISE_KEYWORDS = ["aicte", "governing", "all rights reserved", "visit enquire apply", "mandatory disclosures"]

    # Extract long keywords from the original raw query to identify strict intent
    core_keywords = [w.lower() for w in re.findall(r'\b\w+\b', original_query) if len(w) > 3]

    scored = []
    for r in results:
        chunk_text = r["text"].lower()
        
        # Substring matching for original user intent
        hits = sum(1 for kw in core_keywords if kw in chunk_text)
        
        # Check for data-rich indicators
        data_hits = sum(1 for kw in DATA_KEYWORDS if kw in chunk_text)
        
        # Check for noise/boilerplate
        noise_hits = sum(1 for kw in NOISE_KEYWORDS if kw in chunk_text)
        
        # SCORING LOGIC:
        # +0.20 per user intent word hit
        # +0.10 per data-rich keyword hit
        # -0.05 per noise keyword hit (penalty)
        keyword_boost = (hits * 0.20) + (data_hits * 0.10) - (noise_hits * 0.05)
        
        combined = r["score"] + keyword_boost
        scored.append({**r, "score": combined, "_hits": hits, "_data_hits": data_hits})

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_n]
