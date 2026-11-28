from pathlib import Path

from pypdf import PdfReader

from ..config import CHUNK_OVERLAP, CHUNK_SIZE


# 1. Extract text from PDF (page by page)
def extract_text(pdf_file):
    reader = PdfReader(pdf_file)
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if text and text.strip():
            pages.append({"text": text, "page": page_number})
    return pages


# 2. Split text into overlapping chunks
def split_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and < chunk_size")

    chunks = []
    start = 0
    while start < len(text):
        chunk = text[start:start + chunk_size]
        if chunk.strip():
            chunks.append(chunk.strip())
        start += chunk_size - overlap
    return chunks


# 3. Combine extraction and chunking
def process_pdf(pdf_file, file_name=None):
    """pdf_file: path, open binary file, or BytesIO. file_name: shown in citations."""
    if file_name is None:
        file_name = Path(getattr(pdf_file, "name", str(pdf_file))).name

    all_chunks = []
    for page in extract_text(pdf_file):
        for chunk in split_text(page["text"]):
            all_chunks.append({"text": chunk, "file": file_name, "page": page["page"]})
    return all_chunks
