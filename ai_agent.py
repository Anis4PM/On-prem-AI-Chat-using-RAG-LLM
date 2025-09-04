from langchain_ollama import ChatOllama
from retriever import RAGRetriever
from vector_store import VectorStore

class CourseBot:
    def __init__(self, model_name: str = "llama2"):
        self.llm = ChatOllama(model=model_name, temperature=0.1)
        self.vector_store = VectorStore()
        self.retriever = RAGRetriever(self.vector_store, similarity_threshold=0.19)

    def chat(self, message: str):
        context = self.retriever.retrieve_context(message)
        prompt = f"Using the following course material:\n{context}\n\nAnswer this: {message}"
        response = self.llm.invoke(prompt)
        print("\n=== AI CourseBot Response ===")
        print(response)
        return response

if __name__ == "__main__":
    bot = CourseBot()
    bot.chat("Give me a summary of the history of AI winters and AI summers.")
