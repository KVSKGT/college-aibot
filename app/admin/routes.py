"""Admin routes for PDF upload and index management."""
import logging
import tempfile
import os
import pdfplumber
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.models import AdminUploadResponse
from app.ingestion.cleaner import clean_text
from app.ingestion.chunker import chunk_text
from app.ingestion.embedder import add_to_index

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin", tags=["admin"])

# These will be set by main.py on startup
_index = None
_chunks_meta = None


def set_index_refs(index, chunks_meta):
    global _index, _chunks_meta
    _index = index
    _chunks_meta = chunks_meta


@router.post("/upload", response_model=AdminUploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    """Upload a PDF file, extract text, chunk, embed, and add to the FAISS index."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    if _index is None or _chunks_meta is None:
        raise HTTPException(status_code=503, detail="Index not loaded yet. Please wait.")

    try:
        # Save uploaded file temporarily
        contents = await file.read()
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(contents)
            tmp_path = tmp.name

        # Extract text from PDF
        extracted_text = ""
        with pdfplumber.open(tmp_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    extracted_text += page_text + "\n\n"

        os.unlink(tmp_path)  # Clean up temp file

        if not extracted_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from the PDF.")

        # Clean and chunk
        cleaned = clean_text(extracted_text)
        new_chunks = chunk_text(cleaned, source=file.filename, source_type="pdf_upload")

        if not new_chunks:
            raise HTTPException(status_code=400, detail="No meaningful chunks could be created from this PDF.")

        # Add to index
        add_to_index(_index, _chunks_meta, new_chunks)

        logger.info(f"Admin upload: {file.filename} → {len(new_chunks)} chunks added")

        return AdminUploadResponse(
            status="success",
            filename=file.filename,
            chunks_created=len(new_chunks),
            message=f"Successfully added {len(new_chunks)} chunks from '{file.filename}' to the knowledge base."
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PDF upload failed: {e}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")
