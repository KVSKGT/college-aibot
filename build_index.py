"""Build (or rebuild) the FAISS index from existing scraped data.

Run this script once after scraping, or whenever you want to
re-process the raw data with improved cleaning/chunking.

Usage:
    python build_index.py
"""
import logging
import sys
from pathlib import Path

# Ensure project root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.config import RAW_DIR, PROCESSED_DIR
from app.ingestion.cleaner import clean_text
from app.ingestion.chunker import chunk_text
from app.ingestion.embedder import build_index, save_index

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(levelname)-7s │ %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def load_raw_data() -> list[tuple[str, str, str]]:
    """Load raw text files and return (text, source_name, source_type) tuples."""
    data = []

    # Website text
    website_file = RAW_DIR / "website.txt"
    if website_file.exists():
        text = website_file.read_text(encoding="utf-8", errors="ignore")
        # Split by double-newline to approximate per-page blocks
        pages = text.split("\n\n\n")
        for i, page in enumerate(pages):
            if len(page.strip()) > 50:
                data.append((page, f"vnrvjiet.ac.in (page {i+1})", "website"))
        logger.info(f"Loaded {len(data)} page blocks from website.txt")

    # PDF text
    pdfs_file = RAW_DIR / "pdfs.txt"
    if pdfs_file.exists():
        text = pdfs_file.read_text(encoding="utf-8", errors="ignore")
        data.append((text, "PDF documents", "pdf"))
        logger.info(f"Loaded pdfs.txt ({len(text)} chars)")

    # Individual PDF files (if text was extracted per-file)
    pdf_dir = RAW_DIR / "pdfs"
    if pdf_dir.exists():
        import pdfplumber
        for pdf_file in sorted(pdf_dir.glob("*.pdf")):
            try:
                with pdfplumber.open(pdf_file) as pdf:
                    pdf_text = ""
                    for page in pdf.pages:
                        t = page.extract_text()
                        if t:
                            pdf_text += t + "\n\n"
                    if pdf_text.strip():
                        data.append((pdf_text, pdf_file.name, "pdf"))
            except Exception as e:
                logger.warning(f"Failed to extract {pdf_file.name}: {e}")
        logger.info(f"Processed {len(list(pdf_dir.glob('*.pdf')))} PDF files")

    return data


def main():
    logger.info("=" * 60)
    logger.info("Building FAISS index from raw data")
    logger.info("=" * 60)

    raw_data = load_raw_data()
    if not raw_data:
        logger.error("No raw data found! Run the scraper first.")
        return

    # Clean and chunk all data
    all_chunks = []
    for text, source, source_type in raw_data:
        cleaned = clean_text(text)
        if len(cleaned.strip()) < 30:
            continue
        chunks = chunk_text(cleaned, source=source, source_type=source_type)
        all_chunks.extend(chunks)

    logger.info(f"Total chunks created: {len(all_chunks)}")

    # Show category distribution
    cat_counts = {}
    for c in all_chunks:
        cat = c.get("category", "general")
        cat_counts[cat] = cat_counts.get(cat, 0) + 1
    logger.info("Category distribution:")
    for cat, count in sorted(cat_counts.items(), key=lambda x: -x[1]):
        logger.info(f"  {cat}: {count}")

    # Build and save index
    index, chunks_meta = build_index(all_chunks)
    save_index(index, chunks_meta)

    logger.info("=" * 60)
    logger.info(f"✅ Index built successfully: {len(all_chunks)} chunks, {index.ntotal} vectors")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
