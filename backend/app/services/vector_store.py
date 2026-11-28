"""Per-document FAISS indexes, saved to disk so they survive restarts."""
import json
import shutil
import threading

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from ..config import EMBEDDING_MODEL, INDEX_DIR


class VectorStore:
    def __init__(self):
        self._model = None
        self._cache = {}  # doc_id -> (faiss index, chunks)
        self._lock = threading.Lock()

    @property
    def model(self):
        if self._model is None:
            self._model = SentenceTransformer(EMBEDDING_MODEL)
        return self._model

    def _embed(self, texts):
        vectors = self.model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
        return np.asarray(vectors, dtype="float32")

    def add_document(self, doc_id, chunks):
        if not chunks:
            raise ValueError("No chunks to index")
        vectors = self._embed([c["text"] for c in chunks])
        index = faiss.IndexFlatIP(vectors.shape[1])  # inner product == cosine (vectors are normalized)
        index.add(vectors)

        folder = INDEX_DIR / doc_id
        folder.mkdir(parents=True, exist_ok=True)
        faiss.write_index(index, str(folder / "index.faiss"))
        (folder / "chunks.json").write_text(json.dumps(chunks), encoding="utf-8")
        with self._lock:
            self._cache[doc_id] = (index, chunks)

    def _load(self, doc_id):
        with self._lock:
            if doc_id in self._cache:
                return self._cache[doc_id]
        folder = INDEX_DIR / doc_id
        if not (folder / "index.faiss").exists():
            return None
        index = faiss.read_index(str(folder / "index.faiss"))
        chunks = json.loads((folder / "chunks.json").read_text(encoding="utf-8"))
        with self._lock:
            self._cache[doc_id] = (index, chunks)
        return index, chunks

    def delete_document(self, doc_id):
        with self._lock:
            self._cache.pop(doc_id, None)
        shutil.rmtree(INDEX_DIR / doc_id, ignore_errors=True)

    def search(self, query, doc_ids, top_k=4):
        query_vec = self._embed([query])
        results = []
        for doc_id in doc_ids:
            loaded = self._load(doc_id)
            if loaded is None:
                continue
            index, chunks = loaded
            scores, ids = index.search(query_vec, min(top_k, len(chunks)))
            for score, i in zip(scores[0], ids[0]):
                if i < 0:
                    continue
                item = dict(chunks[i])
                item["document_id"] = doc_id
                item["score"] = float(score)
                results.append(item)
        results.sort(key=lambda r: r["score"], reverse=True)
        return results[:top_k]
