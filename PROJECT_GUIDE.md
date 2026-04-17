# VNR VJIET AI Assistant: Project Deep-Dive

This document provides a comprehensive technical and logical overview of how the VNR Vignana Jyothi Institute of Engineering and Technology (VNRVJIET) AI Assistant was built, from data collection to final deployment.

---

## 🧭 Project Philosophy
The goal was to build a **Grounded AI Assistant**—one that never hallucinates or makes up fake info. We achieved this using **RAG (Retrieval-Augmented Generation)**: instead of relying on the AI's general training data, the system looks up the "Source of Truth" from the college's official PDFs and website before generating an answer.

---

## 🧩 Component Breakdown

### 1. The Ingestion Pipeline (`build_index.py`)
This is the "Brain-Building" phase where raw institutional data is converted into a searchable mathematical index.

- **Data Sources**: The project scrapes `website.txt` (raw college homepage/subpage text) and 45+ official **PDFs** (Admissions guidelines, mandatory disclosures, placement statistics).
- **Text Cleaning (`cleaner.py`)**: Raw internet data is messy. 
    - We implemented custom algorithms to strip out "Institutional Noise"—repeating navigation headers, footer addresses, and copyright boilerplate that would otherwise confuse the AI.
- **Semantic Chunking (`chunker.py`)**: Large documents are broken into "semantic windows" of roughly 180 words. This ensures each search result has enough context without overwhelming the LLM.
- **Vector Transformation (`embedder.py`)**: We use the `all-MiniLM-L6-v2` model to turn each text chunk into a 384-dimensional vector. 
    - *Example*: The sentence "The average salary is 8 LPA" becomes a mathematical coordinate in space.

### 2. Vector Storage (FAISS)
We store these vectors locally in a **FAISS (Facebook AI Similarity Search)** binary index (`faiss_index.bin`). 
- Why? It allows us to find the most relevant pieces of information among thousands of options in less than 2 milliseconds.

### 3. The RAG Pipeline (`pipeline.py`)
This orchestrates the interaction when a user asks a question.

- **Step 1: Intelligent Retrieval (`retriever.py`)**: When you ask "Tell me about placements", the system finds the 300 closest chunks in the FAISS database.
- **Step 2: Weighted Reranking**: Not all relevant chunks are equally good. 
    - We implemented a **Weighted Scorer** that gives a massive rank boost to chunks containing "Hard Data" (LPA, recruitment numbers, company names) and penalizes chunks that look like generic navigation menus.
- **Step 3: Grounded Generation (`generator.py`)**: The top 5 search results are bundled into a prompt sent to **Google Gemini (2.5 Flash)**.
    - We use a **Strict System Instruction**: "Answer ONLY using the provided context. Cite your sources. If the data isn't there, admit it."

### 4. Premium Dark-Mode UI (`ui/`)
A completely custom-built interface using vanilla HTML/CSS/JS (no heavy frameworks like React needed for this performance-first app).
- **Features**: Glassmorphism aesthetic, streaming type-writer effects, source attribution markers, and Web Speech API for voice questions.

---

## 🛠️ Evolution of the Project
During development, we tackled several critical real-world challenges:
1. **The Boilerplate Problem**: Early versions gave generic answers because institutional headers were "poisoning" the search. We fixed this by identifying and stripping 100+ instances of repeating text.
2. **Quota Management**: We implemented custom error handlers for the **Gemini 429 Errors** so that instead of crashing, the UI politely asks the user to wait a few seconds.
3. **Data Completeness**: We built a custom "Fault-Tolerant Downloader" to ensure all 45+ college PDFs were successfully fetched even if they had special characters in their URLs.

---

## 🚀 Future Maintenance
- **Adding new data**: Simply drop a new PDF into `data/raw/pdfs/` and run `python build_index.py`. The machine will automatically clean, chunk, and update the AI's knowledge.
- **Scaling**: The FAISS index is stored locally, meaning this entire app could be deployed to a low-cost private server without an expensive managed vector database subscription.
