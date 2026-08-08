import os
import glob
from chromadb import PersistentClient
from sentence_transformers import SentenceTransformer

CHROMA_PATH = os.getenv("VECTOR_STORE_PATH", "./rag/chroma_db")
DOCS_DIR = os.getenv("DOCUMENT_CORPUS_PATH", "./rag/documents")

def chunk_text(text: str, chunk_size: int = 300, overlap: int = 50) -> list:
    """Splits text into overlapping chunks for context retention."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

def run_ingestion():
    print(f"🚀 Initializing RAG Ingestion into {CHROMA_PATH}...")
    client = PersistentClient(path=CHROMA_PATH)
    
    # Reset collection for clean reproducible setup
    try:
        client.delete_collection("equipment_manuals")
    except Exception:
        pass
        
    collection = client.create_collection(
        name="equipment_manuals",
        metadata={"hnsw:space": "cosine"}
    )
    
    embedder = SentenceTransformer("all-MiniLM-L6-v2")
    
    doc_files = glob.glob(os.path.join(DOCS_DIR, "*.md"))
    if not doc_files:
        print(f"⚠️ No markdown documents found in {DOCS_DIR}")
        return

    documents, embeddings, metadatas, ids = [], [], [], []
    doc_counter = 0

    for file_path in doc_files:
        file_name = os.path.basename(file_path)
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        chunks = chunk_text(content)
        chunk_embeddings = embedder.encode(chunks).tolist()
        
        for idx, (chunk, emb) in enumerate(zip(chunks, chunk_embeddings)):
            doc_id = f"{file_name}_{idx}"
            documents.append(chunk)
            embeddings.append(emb)
            metadatas.append({
                "source": file_name,
                "chunk_id": idx,
                "doc_title": file_name.replace(".md", "").replace("_", " ")
            })
            ids.append(doc_id)
            doc_counter += 1

    collection.add(documents=documents, embeddings=embeddings, metadatas=metadatas, ids=ids)
    print(f"✅ Ingestion Complete: Successfully indexed {doc_counter} chunks from {len(doc_files)} files.")

if __name__ == "__main__":
    run_ingestion()