"""Embedding generation and FAISS index management."""
import json
import logging
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from app.config import (
    EMBEDDING_MODEL, EMBEDDING_DIM, 
    FAISS_INDEX_PATH, CHUNKS_META_PATH,
    PROCESSED_DIR,
)

logger = logging.getLogger(__name__)


def build_index(chunks: list[dict]) -> tuple:
    """Build a FAISS index from chunk metadata dicts.

    Args:
        chunks: list of dicts with 'text', 'source', 'source_type', 'category'

    Returns:
        (faiss_index, chunks_meta list)
    """
    if not chunks:
        raise ValueError("No chunks provided for indexing")

    logger.info(f"Loading embedding model: {EMBEDDING_MODEL}")
    model = SentenceTransformer(EMBEDDING_MODEL)

    texts = [c["text"] for c in chunks]
    logger.info(f"Encoding {len(texts)} chunks...")
    embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=True)
    embeddings = np.array(embeddings, dtype="float32")

    logger.info(f"Building FAISS IndexFlatIP (cosine similarity), dim={EMBEDDING_DIM}")
    index = faiss.IndexFlatIP(EMBEDDING_DIM)
    index.add(embeddings)
    logger.info(f"FAISS index built with {index.ntotal} vectors")

    return index, chunks


def save_index(index, chunks_meta: list[dict]) -> None:
    """Persist FAISS index and chunk metadata to disk."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, FAISS_INDEX_PATH)
    with open(CHUNKS_META_PATH, "w", encoding="utf-8") as f:
        json.dump(chunks_meta, f, ensure_ascii=False, indent=2)
    logger.info(f"Saved FAISS index to {FAISS_INDEX_PATH}")
    logger.info(f"Saved {len(chunks_meta)} chunk metadata entries to {CHUNKS_META_PATH}")


def load_index() -> tuple:
    """Load FAISS index and chunk metadata from disk."""
    index = faiss.read_index(FAISS_INDEX_PATH)
    with open(CHUNKS_META_PATH, "r", encoding="utf-8") as f:
        chunks_meta = json.load(f)
    logger.info(f"Loaded FAISS index with {index.ntotal} vectors")
    return index, chunks_meta


def add_to_index(index, chunks_meta: list[dict], new_chunks: list[dict]) -> tuple:
    """Add new chunks to an existing FAISS index (for admin uploads)."""
    model = SentenceTransformer(EMBEDDING_MODEL)
    texts = [c["text"] for c in new_chunks]
    embeddings = model.encode(texts, normalize_embeddings=True)
    embeddings = np.array(embeddings, dtype="float32")

    index.add(embeddings)
    chunks_meta.extend(new_chunks)

    save_index(index, chunks_meta)
    logger.info(f"Added {len(new_chunks)} chunks, total now: {index.ntotal}")
    return index, chunks_meta
