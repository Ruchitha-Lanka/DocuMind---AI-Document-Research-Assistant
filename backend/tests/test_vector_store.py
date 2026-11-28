from pathlib import Path
from app.services.document_processor import process_pdf
from app.services.vector_store import VectorStore

pdf_path = Path(__file__).parent.parent / "data" / "sample.pdf"
chunks = process_pdf(pdf_path)
print("Total chunks:", len(chunks))

store = VectorStore()
store.add_document("test-doc", chunks)

query = input("\nAsk a question about your PDF: ")
for r in store.search(query, ["test-doc"], top_k=3):
    print("\nFile:", r["file"], "| Page:", r["page"], "| Score:", round(r["score"], 3))
    print(r["text"][:300])
    print("-" * 50)
store.delete_document("test-doc")
