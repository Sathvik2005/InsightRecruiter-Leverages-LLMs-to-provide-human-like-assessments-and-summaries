# AI Resume Screening & Job Matching Platform

## Overview
This is a production-ready, full-stack AI application designed to screen resumes against job descriptions using Retrieval-Augmented Generation (RAG), semantic similarity, and keyword matching. It features a FastAPI backend and a Streamlit frontend.

## Architecture

### Backend (`backend/`)
- **Framework**: FastAPI
- **Resume Parsing**: `pypdf` for text extraction.
- **Embeddings**: `sentence-transformers/all-MiniLM-L6-v2` for generating vector representations of text.
- **Vector Store**: `FAISS` (Facebook AI Similarity Search) for efficient similarity search.
- **Matching Engine**: Combines semantic similarity (Cosine Similarity) and skill overlap (Jaccard Index) to score candidates.
- **LLM Integration**: OpenAI GPT-3.5 (via `openai` library) for generating human-readable summaries and reasoning.
- **Analytics**: `pandas` for data aggregation.

### Frontend (`frontend/`)
- **Framework**: Streamlit
- **Features**: Resume upload, JD input, Matching dashboard, Detailed candidate analysis, and Analytics charts.

## Setup & Installation

1. **Prerequisites**: Python 3.9+

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Variables**:
   Create a `.env` file in the root directory if you want to use the LLM features:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```
   *Note: The system works without an API key, but the "AI Summary" feature will be disabled.*

## Running the Application

### 1. Start the Backend Server
Open a terminal and run:
```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Start the Frontend Application
Open a new terminal and run:
```bash
streamlit run frontend/app.py
```

## Usage Workflow
1. Go to the **Upload Data** page.
2. Upload one or more PDF resumes.
3. Upload a Job Description (PDF) or paste the text.
4. Navigate to **Matching Engine** and click "Run Matching Algorithm".
5. View the ranked table.
6. Go to **Resume Analysis** to see detailed AI-generated feedback for specific candidates.
7. Check **Analytics Dashboard** for aggregate insights.

## Design Decisions
- **In-Memory Storage**: For this capstone/demo version, we use in-memory lists and FAISS indices. In a real production environment, this would be replaced by a database (PostgreSQL) and a persistent vector store (Pinecone/Weaviate).
- **Modular Services**: The backend is split into `services/` to ensure separation of concerns (Loader, Embedding, Matching, RAG).
- **Hybrid Scoring**: We don't rely solely on vector similarity. We mix it with explicit skill matching to ensure candidates with specific required hard skills aren't missed just because the semantic context is slightly different.
