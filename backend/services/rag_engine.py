import faiss
import numpy as np
from typing import List, Dict, Tuple

class RAGEngine:
    def __init__(self, dimension: int = 384):
        # 384 is the dimension for all-MiniLM-L6-v2
        self.dimension = dimension
        self.index = faiss.IndexFlatL2(dimension)
        self.chunks = [] # Store text chunks corresponding to vectors
        self.metadata = [] # Store metadata (filename, etc.) for each chunk

    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """
        Simple sliding window chunking.
        """
        words = text.split()
        chunks = []
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            chunks.append(chunk)
        return chunks

    def add_documents(self, documents: List[Dict], embedding_service):
        """
        documents: List of dicts with 'content' and 'filename'
        """
        new_vectors = []
        
        for doc in documents:
            text_chunks = self.chunk_text(doc['content'])
            
            for chunk in text_chunks:
                vector = embedding_service.generate_embedding(chunk)
                new_vectors.append(vector)
                self.chunks.append(chunk)
                self.metadata.append(doc) # Store reference to full doc info
        
        if new_vectors:
            new_vectors_np = np.array(new_vectors).astype('float32')
            self.index.add(new_vectors_np)

    def search(self, query_vector: np.ndarray, k: int = 5) -> List[Dict]:
        if self.index.ntotal == 0:
            return []
        
        # FAISS expects 2D array
        query_vector = query_vector.reshape(1, -1).astype('float32')
        distances, indices = self.index.search(query_vector, k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1 and idx < len(self.chunks):
                results.append({
                    "chunk": self.chunks[idx],
                    "metadata": self.metadata[idx],
                    "distance": float(distances[0][i])
                })
        return results
    
    def clear(self):
        self.index = faiss.IndexFlatL2(self.dimension)
        self.chunks = []
        self.metadata = []
