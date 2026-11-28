const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

export const fileUrl = (docId, page) => `${BASE}/api/documents/${docId}/file#page=${page}`;

export function getSessionId() {
  let id = localStorage.getItem("documind_session");
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem("documind_session", id);
  }
  return id;
}

async function request(path, options) {
  const res = await fetch(`${BASE}${path}`, options);
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      detail = (await res.json()).detail || detail;
    } catch {}
    throw new Error(detail);
  }
  return res.json();
}

export const listDocuments = () => request("/api/documents");

export function uploadDocuments(files) {
  const form = new FormData();
  files.forEach((f) => form.append("files", f));
  return request("/api/documents", { method: "POST", body: form });
}

export const deleteDocument = (id) => request(`/api/documents/${id}`, { method: "DELETE" });

export const getHistory = (sessionId) => request(`/api/history/${sessionId}`);

export const clearHistory = (sessionId) =>
  request(`/api/history/${sessionId}`, { method: "DELETE" });

export const askQuestion = (question, sessionId, documentIds) =>
  request("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, session_id: sessionId, document_ids: documentIds }),
  });
