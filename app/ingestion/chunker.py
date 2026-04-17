"""Sentence-aware chunking with source metadata and category auto-detection."""
import re
from app.config import CHUNK_SIZE, CHUNK_OVERLAP, CATEGORY_KEYWORDS


def chunk_text(text: str, source: str = "", source_type: str = "website") -> list[dict]:
    """Split text into semantically meaningful chunks with metadata.

    Returns a list of dicts: {text, source, source_type, category, word_count}
    """
    sentences = _split_sentences(text)
    if not sentences:
        return []

    chunks = []
    current_words: list[str] = []
    current_length = 0

    for sentence in sentences:
        words = sentence.split()
        if not words:
            continue

        current_words.extend(words)
        current_length += len(words)

        if current_length >= CHUNK_SIZE:
            chunk_text_str = " ".join(current_words)
            # Only keep chunks with enough substance
            if current_length >= 20:
                category = _detect_category(chunk_text_str)
                chunks.append({
                    "text": chunk_text_str,
                    "source": source,
                    "source_type": source_type,
                    "category": category,
                    "word_count": current_length,
                })

            # Overlap: keep the last N words for context continuity
            current_words = current_words[-CHUNK_OVERLAP:]
            current_length = len(current_words)

    # Don't forget the last chunk
    if current_length >= 20:
        chunk_text_str = " ".join(current_words)
        category = _detect_category(chunk_text_str)
        chunks.append({
            "text": chunk_text_str,
            "source": source,
            "source_type": source_type,
            "category": category,
            "word_count": current_length,
        })

    return chunks


def _split_sentences(text: str) -> list[str]:
    """Split text into sentences using regex-based sentence boundary detection."""
    # Split on period-space, exclamation, question mark, or double newlines
    sentences = re.split(r'(?<=[.!?])\s+|\n\n+', text)
    # Filter empty strings
    return [s.strip() for s in sentences if s.strip()]


def _detect_category(text: str) -> str:
    """Auto-detect the most likely category for a chunk based on keyword frequency."""
    text_lower = text.lower()
    best_category = "general"
    best_score = 0

    for category, keywords in CATEGORY_KEYWORDS.items():
        score = sum(text_lower.count(kw) for kw in keywords)
        if score > best_score:
            best_score = score
            best_category = category

    return best_category if best_score >= 2 else "general"
