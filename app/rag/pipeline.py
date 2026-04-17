"""Full RAG pipeline orchestration: expand → retrieve → rerank → generate."""
import logging
from app.config import TOP_K_RETRIEVAL, TOP_K_FINAL
from app.rag.retriever import retrieve, rerank
from app.rag.generator import generate_answer
from app.rag.query_expander import expand_query
from app.models import QueryResponse, SourceAttribution

logger = logging.getLogger(__name__)


def run_pipeline(
    query: str,
    index,
    chunks_meta: list[dict],
    conversation_history: list[dict] | None = None,
    category_filter: str | None = None,
) -> QueryResponse:
    """Execute the full RAG pipeline.

    Steps:
    1. Query expansion (if query is short/vague)
    2. Retrieve top-K from FAISS
    3. Re-rank to top-N
    4. Generate grounded answer with source attribution
    """
    logger.info(f"━━━ RAG Pipeline Start ━━━")
    logger.info(f"Query: {query}")
    logger.info(f"Category filter: {category_filter}")

    # ── Step 1: Query Expansion ──────────────────────────────────────
    expanded = expand_query(query)
    search_query = expanded if expanded else query
    if expanded:
        logger.info(f"Expanded query: {expanded}")

    # ── Step 2: Retrieve from FAISS ──────────────────────────────────
    raw_results = retrieve(
        search_query, index, chunks_meta,
        k=TOP_K_RETRIEVAL,
        category_filter=category_filter,
    )

    if not raw_results:
        logger.warning("No chunks retrieved!")
        return QueryResponse(
            answer="I don't have enough information about that topic. Please try rephrasing your question or asking about a different topic related to VNRVJIET.",
            sources=[],
            expanded_query=expanded,
            debug_chunks=[],
        )

    # ── Step 3: Re-rank ──────────────────────────────────────────────
    reranked = rerank(query, search_query, raw_results, top_n=TOP_K_FINAL)
    logger.info(f"Re-ranked: kept top {len(reranked)} of {len(raw_results)} results")

    for i, r in enumerate(reranked):
        logger.info(f"  Chunk {i+1} [score={r['score']:.3f}] [{r['category']}] {r['text'][:80]}...")

    # ── Step 4: Generate Answer ──────────────────────────────────────
    answer = generate_answer(query, reranked, conversation_history)

    # ── Build Response ───────────────────────────────────────────────
    sources = [
        SourceAttribution(
            chunk_text=r["text"][:300] + ("..." if len(r["text"]) > 300 else ""),
            source=r.get("source", ""),
            category=r.get("category", "general"),
            score=round(r["score"], 4),
        )
        for r in reranked
    ]

    logger.info(f"━━━ RAG Pipeline Complete ━━━")

    return QueryResponse(
        answer=answer,
        sources=sources,
        expanded_query=expanded,
        debug_chunks=[r["text"][:200] for r in reranked],
    )
