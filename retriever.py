def get_first_element(item):
    """
    Recursively get the first non-list element of item.
    Returns None if the item is an empty list or cannot be unpacked.
    """
    while isinstance(item, list):
        if not item:
            return None
        item = item[0]
    return item

from vector_store import VectorStore
from typing import List, Dict

class RAGRetriever:
    def __init__(self, vector_store: VectorStore, similarity_threshold: float = 0.7):
        self.vector_store = vector_store
        self.similarity_threshold = similarity_threshold

        

    
    def retrieve_context(self, query: str, max_chunks: int = 5) -> str:
        results = self.vector_store.search(query, n_results=max_chunks)
        relevant_docs = []
        for doc, metadata, distance in zip(
            results['documents'], 
            results['metadatas'], 
            results['distances']
        ):
            # Unpack doc, metadata, and distance if they're lists
            doc = get_first_element(doc)
            metadata = get_first_element(metadata)
            distance = get_first_element(distance)
            # Skip any cases where unpacking failed
            if (doc is None) or (metadata is None) or (distance is None):
                continue
            # Defensive: make sure distance is numeric
            if not isinstance(distance, (int, float)):
                try:
                    distance = float(distance)
                except Exception:
                    continue
            similarity = 1 - distance
            if similarity >= self.similarity_threshold:
                relevant_docs.append((doc,metadata))
        if not relevant_docs:
            return "No relevant information found in the knowledge base."
        context = "\n\n".join([
            f"Source: {metadata.get('file_name', 'Unknown Source')}\n{doc}"
            for doc, metadata in relevant_docs
        ])
        return context

    def get_source_references(self, query: str, max_chunks: int = 5) -> list:
        results = self.vector_store.search(query, n_results=max_chunks)
        sources = set()
        for metadata, distance in zip(results['metadatas'], results['distances']):
            metadata = get_first_element(metadata)
            distance = get_first_element(distance)
            if distance is None or metadata is None:
                continue
            if not isinstance(distance, (int, float)):
                try:
                    distance = float(distance)
                except Exception:
                    continue
            similarity = 1 - distance
            if similarity >= self.similarity_threshold and isinstance(metadata, dict) and 'file_name' in metadata:
                sources.add(metadata['file_name'])
        return list(sources)

if __name__ == "__main__":
    vs = VectorStore()
    retriever = RAGRetriever(vs)
    question = "List the different applications of Gen AI"
    print("Top knowledge base matches:\n")
    print(retriever.retrieve_context(question))
    print("\nSource references:")
    print(retriever.get_source_references(question))
