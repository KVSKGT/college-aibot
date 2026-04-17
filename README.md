# 🎓 VNR VJIET AI College Assistant

A state-of-the-art, RAG-enabled AI assistant for the residents, students, and applicants of VNR Vignana Jyothi Institute of Engineering and Technology (VNRVJIET).

---

## 🌟 Overview
This assistant uses **Retrieval-Augmented Generation (RAG)** to provide grounded, hallucination-free answers using the official VNRVJIET website and PDF documents as its primary knowledge source. 

- **Accuracy**: Answers only using verified institutional data.
- **Speed**: Local FAISS vector index for millisecond-latency retrieval.
- **Privacy**: No need for cloud-hosted vector databases; all embeddings are local.
- **Experience**: Premium dark-mode UI with streaming responses and voice input.

---

## 📖 Essential Documentation
For a deep-dive into how this project works, including its architecture, cleaning logic, and the "Brain-Building" process, please read:

👉 **[PROJECT_GUIDE.md — Full Technical Overview](./PROJECT_GUIDE.md)**

---

## 🚀 Quick Start

### 1. Configure the Environment
Create a `.env` file in the root directory:
```env
GEMINI_API_KEY=your_key_here
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Build the Brain (Vector Index)
```bash
python build_index.py
```

### 4. Run the Server
```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
Open **[http://127.0.0.1:8000](http://127.0.0.1:8000)** to start chatting!

---

## 📁 System Structure
- `/app`: Backend logic (FastAPI, FAISS, Gemini Integration).
- `/ui`: Modern glassmorphism frontend (HTML/CSS/JS).
- `/data`: Raw PDFs/Text and the generated Vector Database.
- `build_index.py`: The data-processing script.
