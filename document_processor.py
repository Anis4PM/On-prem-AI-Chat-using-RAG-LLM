import os
import pdfplumber
from pathlib import Path
from typing import List, Dict
from langchain.text_splitter import RecursiveCharacterTextSplitter

class DocumentProcessor:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
        )

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        text = ""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"Error processing {pdf_path}: {e}")
        return text

    def process_documents(self, data_dir: str) -> List[Dict]:
        documents = []
        data_path = Path(data_dir)

        for file_path in data_path.rglob("*.pdf"):
            print(f"Processing: {file_path}")
            text = self.extract_text_from_pdf(str(file_path))

            if text.strip():
                chunks = self.text_splitter.split_text(text)

                for i, chunk in enumerate(chunks):
                    documents.append({
                        'content': chunk,
                        'source': str(file_path),
                        'chunk_id': i,
                        'metadata': {
                            'file_name': file_path.name,
                            'file_type': 'pdf',
                            'chunk_index': i,
                            'total_chunks': len(chunks)
                        }
                    })
                print(f"Total chunks processed: {len(documents)}")
                if documents:
                  print("Data Chunk added")
                  #print(documents[0]['content'])
                else:
                  print("No text content extracted from your PDFs.")
        return documents

if __name__ == "__main__":
    processor = DocumentProcessor()
    docs = processor.process_documents("../data")
    