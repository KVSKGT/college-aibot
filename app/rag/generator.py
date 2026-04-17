"""LLM answer generation using Google Gemini."""
import logging
from google import genai
from app.config import GEMINI_API_KEY, GEMINI_MODEL, LLM_TEMPERATURE, MAX_OUTPUT_TOKENS

logger = logging.getLogger(__name__)

_client = None

SYSTEM_PROMPT = """You are a helpful and knowledgeable AI assistant for VNR Vignana Jyothi Institute of Engineering and Technology (VNRVJIET), Hyderabad.

RULES:
1. Answer the question ONLY using the provided context below.
2. If the answer is not present in the context, say "I don't have enough information about that based on the available data."
3. Be concise, factual, and well-structured.
4. Use bullet points or numbered lists when listing multiple items.
5. Cite specific details from the context (names, numbers, dates) when available.
6. Do NOT make up or hallucinate any information.
7. Always be polite and professional.
8. If the question is a greeting, respond warmly and mention you can help with questions about VNRVJIET."""


def _get_client():
    global _client
    if _client is None:
        if not GEMINI_API_KEY:
            logger.error("GEMINI_API_KEY not set!")
            return None
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client


def generate_answer(query: str, context_chunks: list[dict],
                    conversation_history: list[dict] | None = None) -> str:
    """Generate an answer grounded in the retrieved context chunks."""
    client = _get_client()
    if client is None:
        return ("⚠️ **GEMINI_API_KEY is not configured.** Please create a `.env` file in the project root with:\n\n"
                "`GEMINI_API_KEY=your-key-here`\n\n"
                "Then restart the server. You can get a free API key at https://aistudio.google.com/apikey")

    # Build context string with source attribution
    context_parts = []
    for i, chunk in enumerate(context_chunks, 1):
        source_label = chunk.get("source", "Unknown")
        context_parts.append(f"[Source {i}: {source_label}]\n{chunk['text']}")

    context_str = "\n\n---\n\n".join(context_parts)

    # Build conversation context for multi-turn
    history_str = ""
    if conversation_history:
        history_parts = []
        for msg in conversation_history[-6:]:  # Last 3 turns max
            role = msg.get("role", "user")
            content = msg.get("content", "")
            history_parts.append(f"{role.capitalize()}: {content}")
        history_str = "\n".join(history_parts)
        history_str = f"\n\nPrevious conversation:\n{history_str}\n"

    user_prompt = f"""{history_str}
Context:
{context_str}

Question: {query}

Provide a clear, accurate answer based ONLY on the context above."""

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=user_prompt,
            config=genai.types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=LLM_TEMPERATURE,
                max_output_tokens=MAX_OUTPUT_TOKENS,
            ),
        )
        answer = response.text
        logger.info(f"Generated answer ({len(answer)} chars) for: '{query[:60]}'")
        return answer

    except Exception as e:
        err_msg = str(e).lower()
        if "429" in err_msg or "resource_exhausted" in err_msg:
            logger.warning(f"Gemini API Quota Exceeded: {e}")
            return ("⚠️ **Wait a moment!** The AI service is currently busy due to free-tier rate limits (15 requests per minute).\n\n"
                    "Please wait about 20-30 seconds and try again. Your data is safe!")
        
        logger.error(f"LLM generation failed: {e}")
        return f"I'm sorry, I encountered an error generating a response. Please try again. (Error: {type(e).__name__})"
