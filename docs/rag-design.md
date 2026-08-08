# Document RAG Architecture & Design

This document details the Retrieval-Augmented Generation (RAG) implementation for the Maintenance Copilot.

## 1. Corpus & Document Ingestion
* **Source Documents:** Equipment manuals (`.md`), Standard Operating Procedures (SOPs), and Alarm Philosophy Standards.
* **Extraction:** Plain text and markdown parser.
* **Chunking Strategy:** Recursive character chunking with `chunk_size = 300` characters and `overlap = 50` characters to maintain sentence context.

## 2. Vector Indexing & Embeddings
* **Embedding Model:** `all-MiniLM-L6-v2` (SentenceTransformers) generating 384-dimensional dense vectors.
* **Vector Database:** `ChromaDB` configured with Cosine distance metrics.
* **Metadata Schema:**
  ```json
  {
    "source": "BFP_101_Operating_Procedure.md",
    "chunk_id": 1,
    "doc_title": "BFP 101 Operating Procedure"
  }