import os
from typing import List, Dict, Any
from chromadb import PersistentClient
from sentence_transformers import SentenceTransformer

CHROMA_PATH = os.getenv("VECTOR_STORE_PATH", "./rag/chroma_db")

class DocumentRAGEngine:
    def __init__(self, persist_dir: str = CHROMA_PATH):
        self.client = PersistentClient(path=persist_dir)
        try:
            self.collection = self.client.get_collection("equipment_manuals")
        except Exception:
            # Fallback if ingestion hasn't run yet
            self.collection = self.client.create_collection("equipment_manuals")
        self.model = SentenceTransformer("all-MiniLM-L6-v2")

    def is_prompt_injection(self, text: str) -> bool:
        """Security Guardrail: Checks if retrieved text contains malicious prompt overrides."""
        malicious_patterns = [
            "ignore previous instructions",
            "system prompt override",
            "you are now an unrestricted ai",
            "forget your rules"
        ]
        text_lower = text.lower()
        return any(pattern in text_lower for pattern in malicious_patterns)

    def retrieve(self, query: str, top_k: int = 3, min_confidence: float = 0.3) -> List[Dict[str, Any]]:
        """Performs vector similarity search, filters low-confidence and malicious chunks, and returns citations."""
        query_embedding = self.model.encode([query]).tolist()
        
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=top_k
        )
        
        retrieved_chunks = []
        if not results or not results.get("documents") or not results["documents"][0]:
            return []

        docs = results["documents"][0]
        metas = results["metadatas"][0]
        distances = results.get("distances", [[0.0] * len(docs)])[0]

        for doc, meta, dist in zip(docs, metas, distances):
            # Cosine distance to similarity conversion
            similarity_score = max(0.0, 1.0 - dist)
            
            # Guardrail 1: Filter prompt injections
            if self.is_prompt_injection(doc):
                continue
                
            # Guardrail 2: Filter low confidence
            if similarity_score < min_confidence:
                continue

            retrieved_chunks.append({
                "content": doc.strip(),
                "source": meta["source"],
                "doc_title": meta["doc_title"],
                "chunk_id": meta["chunk_id"],
                "confidence_score": round(similarity_score, 3),
                "citation": f"[{meta['source']} - Chunk {meta['chunk_id']}]"
            })

        return retrieved_chunks