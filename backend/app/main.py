import io
from datetime import datetime, timezone
from typing import List, Optional
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from .config import CORS_ORIGINS, MAX_UPLOAD_MB, TOP_K, UPLOAD_DIR
from .database import create_database
from .services.document_processor import process_pdf
from .services.llm import LLMConfigError, generate_answer
from .services.vector_store import VectorStore

app = FastAPI(title="DocuMind API")
app.add_middleware(
    CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["*"], allow_headers=["*"]
)

db = create_database()
store = VectorStore()


class ChatRequest(BaseModel):
    question: str
    session_id: str = "default"
    document_ids: Optional[List[str]] = None


@app.get("/api/health")
def health():
    return {"status": "ok", "database": db.kind}


@app.get("/api/documents")
def list_documents():
    return db.list_documents()


@app.post("/api/documents")
def upload_documents(files: List[UploadFile] = File(...)):
    added, errors = [], []
    for f in files:
        name = f.filename or "document.pdf"
        if not name.lower().endswith(".pdf"):
            errors.append(f"{name}: only PDF files are supported")
            continue
        data = f.file.read()
        if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
            errors.append(f"{name}: larger than {MAX_UPLOAD_MB} MB")
            continue
        try:
            chunks = process_pdf(io.BytesIO(data), file_name=name)
        except Exception:
            errors.append(f"{name}: could not read this PDF")
            continue
        if not chunks:
            errors.append(f"{name}: no readable text (scanned PDFs are not supported yet)")
            continue

        doc_id = uuid4().hex
        (UPLOAD_DIR / f"{doc_id}.pdf").write_bytes(data)
        store.add_document(doc_id, chunks)
        record = {
            "id": doc_id,
            "name": name,
            "pages": max(c["page"] for c in chunks),
            "chunks": len(chunks),
            "uploaded_at": datetime.now(timezone.utc).isoformat(),
        }
        db.add_document(record)
        added.append(record)
    return {"documents": added, "errors": errors}


@app.delete("/api/documents/{doc_id}")
def delete_document(doc_id: str):
    if not db.delete_document(doc_id):
        raise HTTPException(404, "Document not found")
    store.delete_document(doc_id)
    (UPLOAD_DIR / f"{doc_id}.pdf").unlink(missing_ok=True)
    return {"deleted": doc_id}


@app.get("/api/documents/{doc_id}/file")
def get_file(doc_id: str):
    path = UPLOAD_DIR / f"{doc_id}.pdf"
    if not path.exists():
        raise HTTPException(404, "File not found")
    return FileResponse(path, media_type="application/pdf")


@app.post("/api/chat")
def chat(req: ChatRequest):
    question = req.question.strip()
    if not question:
        raise HTTPException(400, "Question is empty")

    known = {d["id"] for d in db.list_documents()}
    ids = [i for i in (req.document_ids or known) if i in known]
    if not ids:
        raise HTTPException(400, "Upload and select at least one document first")

    sources = store.search(question, ids, TOP_K)
    if not sources:
        raise HTTPException(404, "No relevant content found")

    history = [
        {"role": m["role"], "content": m["content"]}
        for m in db.get_history(req.session_id)[-6:]
    ]
    try:
        answer = generate_answer(question, sources, history)
    except LLMConfigError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(502, f"Groq API error: {e}")

    db.add_message(req.session_id, "user", question)
    db.add_message(req.session_id, "assistant", answer, sources)
    return {"answer": answer, "sources": sources}


@app.get("/api/history/{session_id}")
def history(session_id: str):
    return db.get_history(session_id)


@app.delete("/api/history/{session_id}")
def clear_history(session_id: str):
    db.clear_history(session_id)
    return {"cleared": True}
