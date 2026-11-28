import { useEffect, useState } from "react";
import Sidebar from "./components/Sidebar.jsx";
import Chat from "./components/Chat.jsx";
import {
  clearHistory,
  deleteDocument,
  getHistory,
  getSessionId,
  listDocuments,
  uploadDocuments,
} from "./api.js";

export default function App() {
  const [sessionId] = useState(getSessionId);
  const [documents, setDocuments] = useState([]);
  const [selected, setSelected] = useState([]);
  const [messages, setMessages] = useState([]);
  const [notice, setNotice] = useState(null);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    listDocuments()
      .then((docs) => {
        setDocuments(docs);
        setSelected(docs.map((d) => d.id));
      })
      .catch(() => setNotice("Can't reach the server. Start the backend on port 8000."));
    getHistory(sessionId).then(setMessages).catch(() => {});
  }, [sessionId]);

  async function handleUpload(files) {
    setUploading(true);
    setNotice(null);
    try {
      const { documents: added, errors } = await uploadDocuments(files);
      setDocuments((prev) => [...added, ...prev]);
      setSelected((prev) => [...prev, ...added.map((d) => d.id)]);
      if (errors.length) setNotice(errors.join(" • "));
    } catch (e) {
      setNotice(e.message);
    } finally {
      setUploading(false);
    }
  }

  async function handleDelete(id) {
    await deleteDocument(id);
    setDocuments((prev) => prev.filter((d) => d.id !== id));
    setSelected((prev) => prev.filter((x) => x !== id));
  }

  const toggle = (id) =>
    setSelected((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));

  async function handleClear() {
    await clearHistory(sessionId);
    setMessages([]);
  }

  return (
    <div className="app">
      <Sidebar
        documents={documents}
        selected={selected}
        onToggle={toggle}
        onUpload={handleUpload}
        onDelete={handleDelete}
        uploading={uploading}
      />
      <Chat
        sessionId={sessionId}
        messages={messages}
        setMessages={setMessages}
        selected={selected}
        hasDocuments={documents.length > 0}
        notice={notice}
        onClear={handleClear}
      />
    </div>
  );
}
