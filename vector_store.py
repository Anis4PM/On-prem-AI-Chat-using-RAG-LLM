import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict
import os

class VectorStore:
    def __init__(self, persist_directory: str = "../embeddings"):
        self.persist_directory = persist_directory
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.collection = self.client.get_or_create_collection(
            name="coursebot_knowledge",
            metadata={"description": "AI Business Strategy course content"}
        )

    def add_documents(self, documents: List[Dict]):
        if not documents:
            print("No documents to add! Please check your PDFs and document processor.")
            return
        texts = [doc['content'] for doc in documents]
        metadatas = [doc['metadata'] for doc in documents]
        ids = [f"{doc['source']}_chunk_{doc['chunk_id']}" for doc in documents]
        embeddings = self.embedding_model.encode(texts).tolist()
        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
        print(f"Added {len(documents)} documents to vector store")
        print("Collection count:", self.collection.count())
        print("Example stored document:")
        print(texts[0])

    def search(self, query: str, n_results: int = 5) -> Dict:
        query_embedding = self.embedding_model.encode([query]).tolist()
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=n_results,
            include=['documents', 'metadatas', 'distances']
        )
        print("DEBUG RAW SEARCH RESULTS:", results)
        return {
            'documents': results['documents'][0],
            'metadatas': results['metadatas'],
            'distances': results['distances']
        }

if __name__ == "__main__":
    from document_processor import DocumentProcessor
    processor = DocumentProcessor()
    documents = processor.process_documents("../data")
    vs = VectorStore()
    vs.add_documents(documents)
    vs.search("What is artificial intelligence?")
