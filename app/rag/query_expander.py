import logging
import os
from google import genai

from app.config import GEMINI_API_KEY, GEMINI_MODEL

logger = logging.getLogger(__name__)

EXPANSION_PROMPT = """You are an AI search query expander for a college (VNR VJIET) assistant.
Your job is to take a short, vague user query and expand it into a keyword-rich search string 
optimized for semantic and BM25 vector retrieval.

Include synonyms and related context (e.g. if asking for "fees", add "tuition, hostel, structure, semester").
Output ONLY the expanded query string, no quotes, no conversational text.
"""


def expand_query(query: str) -> str | None:
    """Uses Gemini to expand short, vague queries into keyword-rich searches.
    
    Disabled to preserve Gemini API rate limits (15 RPM).
    """
    return None
