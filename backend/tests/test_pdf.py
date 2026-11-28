from pathlib import Path
from app.services.document_processor import process_pdf

pdf_path = Path(__file__).parent.parent / "data" / "sample.pdf"
print("PDF path:", pdf_path)
print("PDF exists:", pdf_path.exists())

with open(pdf_path, "rb") as file:
    chunks = process_pdf(file)
    print("Total chunks:", len(chunks))
    for i, chunk in enumerate(chunks):
        print(f"\nChunk {i+1}")
        print("File:", chunk["file"])
        print("Page:", chunk["page"])
        print("Text:", chunk["text"][:150])
