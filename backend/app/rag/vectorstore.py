"""
Lightweight in-memory vector store using sentence-transformers embeddings
and numpy cosine similarity -- no compiled/native dependencies (unlike
ChromaDB's hnswlib), so it installs cleanly on any Python version without
needing C++ build tools. Rebuilt from the Markdown knowledge base on every
backend startup, so edits to the .md files are always picked up.

This is intentionally simple: fine for a knowledge base of this size
(dozens of chunks). For a much larger KB, swap in a real vector DB later --
the query()/rebuild() interface stays the same either way.
"""
import numpy as np
from sentence_transformers import SentenceTransformer

from app.rag.loader import KBChunk, load_knowledge_base


class VectorStore:
    def __init__(self, chroma_dir: str, kb_dir: str, embedding_model: str):
        # chroma_dir kept for interface/config compatibility; unused here.
        self.kb_dir = kb_dir
        self.model = SentenceTransformer(embedding_model)
        self.chunks: list[KBChunk] = []
        self.embeddings: np.ndarray | None = None

    def rebuild(self) -> int:
        """Re-loads and re-embeds all knowledge-base chunks."""
        self.chunks = load_knowledge_base(self.kb_dir)

        if not self.chunks:
            self.embeddings = None
            return 0

        texts = [c.content for c in self.chunks]
        vectors = self.model.encode(texts, normalize_embeddings=True)
        self.embeddings = np.array(vectors, dtype=np.float32)
        return len(self.chunks)

    def query(self, question: str, n_results: int = 4) -> list[dict]:
        if self.embeddings is None or len(self.chunks) == 0:
            return []

        query_vec = self.model.encode([question], normalize_embeddings=True)[0]
        # Cosine similarity == dot product since both are normalized.
        scores = self.embeddings @ query_vec

        top_k = min(n_results, len(self.chunks))
        top_indices = np.argsort(scores)[::-1][:top_k]

        out = []
        for idx in top_indices:
            chunk = self.chunks[int(idx)]
            out.append(
                {
                    "content": chunk.content,
                    "source_file": chunk.source_file,
                    "heading": chunk.heading,
                    "distance": float(1 - scores[int(idx)]),
                }
            )
        return out
