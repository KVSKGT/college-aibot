"""Central configuration for the VNR VJIET AI Assistant."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── Paths ──────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
UI_DIR = BASE_DIR / "ui"

# ── FAISS / Embeddings ─────────────────────────────────────────────────
FAISS_INDEX_PATH = str(PROCESSED_DIR / "faiss_index.bin")
CHUNKS_META_PATH = str(PROCESSED_DIR / "chunks_meta.json")
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIM = 384

# ── Chunking ───────────────────────────────────────────────────────────
CHUNK_SIZE = 180          # target words per chunk
CHUNK_OVERLAP = 50        # overlap words between consecutive chunks

# ── Retrieval ──────────────────────────────────────────────────────────
TOP_K_RETRIEVAL = 300     # fetch from FAISS before re‑ranking
TOP_K_FINAL = 5           # chunks sent to the LLM after re‑ranking

# ── LLM ────────────────────────────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-2.5-flash"
LLM_TEMPERATURE = 0.1
MAX_OUTPUT_TOKENS = 4096

# ── Scraper ────────────────────────────────────────────────────────────
BASE_URL = "https://vnrvjiet.ac.in/"
MAX_PAGES = 50
SCRAPE_TIMEOUT = 10

# ── Categories (auto‑detected during chunking) ─────────────────────────
CATEGORY_KEYWORDS = {
    "placements":  ["placement", "placements", "recruit", "recruiter", "hired", "ctc", "lpa", "package", "offer", "campus hire"],
    "academics":   ["academic", "curriculum", "syllabus", "semester", "regulation", "examination", "exam", "grading", "cgpa", "sgpa"],
    "admissions":  ["admission", "eamcet", "eapcet", "cutoff", "intake", "eligibility", "category-b", "convener", "management quota"],
    "hostel":      ["hostel", "mess", "accommodation", "boarding", "laundry", "room", "warden"],
    "fees":        ["fee", "tuition", "payment", "scholarship", "concession"],
    "committees":  ["committee", "cell", "grievance", "anti-ragging", "icc", "iqac"],
    "departments": ["department", "cse", "ece", "eee", "eie", "mech", "civil", "it ", "automobile", "biotechnology"],
    "research":    ["research", "patent", "publication", "phd", "journal", "paper"],
    "campus":      ["campus", "library", "sports", "transport", "food court", "activity centre", "lab ", "labs"],
    "clubs":       ["club", "chapter", "society", "ieee", "acm", "nss", "livewire", "crescendo", "dramatrix"],
}
