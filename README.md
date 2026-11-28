# DocuMind — Source-Cited Document Q&A (RAG)

Upload PDFs, ask questions, get answers with page citations and the exact passage highlighted.

```
PDF → extract per page → overlapping chunks → MiniLM embeddings → FAISS (saved per document)
Question → embed → top-k chunks → Grok (answers only from them) → answer + sources
React UI  ⇄  FastAPI  ⇄  RAG engine  ⇄  MongoDB (documents + chat history)
```

## Folder structure

```
DocuMind/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI routes
│   │   ├── config.py               # settings from .env
│   │   ├── database.py             # MongoDB (falls back to memory)
│   │   └── services/
│   │       ├── document_processor.py   # your extract + chunk code
│   │       ├── vector_store.py         # embeddings + FAISS
│   │       └── llm.py                  # Grok prompt + call
│   ├── data/                       # uploads + FAISS indexes (auto-created)
│   ├── tests/                      # your test scripts (put sample.pdf in data/)
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/ (App.jsx, api.js, components/, styles.css)
    ├── index.html, package.json, vite.config.js
```

## Run it (Windows)

**1. Backend**
```
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```
Open `backend/.env` and set `GROK_API_KEY` to an API key from the
[xAI API Console](https://console.x.ai/). For example:
```
GROK_API_KEY=<paste-your-xAI-api-key-here>
GROK_MODEL=grok-3-mini
```
Keep the real key in `backend/.env`; never commit it or put it in frontend code.
The backend calls xAI's OpenAI-compatible API and retains conversation history
through the application's existing history store.
Then:
```
uvicorn app.main:app --reload --port 8000
```
Check http://localhost:8000/api/health and http://localhost:8000/docs.

**2. Frontend** (new terminal)
```
cd frontend
npm install
npm run dev
```
Open http://localhost:5173.

**3. MongoDB (optional)** — install MongoDB Community or use a free Atlas URI in `MONGO_URI`. Without it the app still works, but documents and chat history reset when the server restarts.

## Run your tests
From `backend/` with the venv active:
```
python -m tests.test_processor
python -m tests.test_pdf
python -m tests.test_vector_store
```

## API
| Method | Route | Purpose |
|---|---|---|
| GET | /api/health | status + database in use |
| GET/POST | /api/documents | list / upload PDFs |
| DELETE | /api/documents/{id} | remove PDF + its index |
| GET | /api/documents/{id}/file | open the PDF (used by "Open page") |
| POST | /api/chat | ask a question |
| GET/DELETE | /api/history/{session} | load / clear chat |

## Limits
Text-based PDFs only (scanned PDFs need OCR). Always verify answers against the highlighted source.
