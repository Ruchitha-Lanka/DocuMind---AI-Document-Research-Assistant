import { useEffect, useRef, useState } from "react";
import SourceCard from "./SourceCard.jsx";
import { askQuestion } from "../api.js";

export default function Chat({ sessionId, messages, setMessages, selected, hasDocuments, notice, onClear }) {
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const bottom = useRef(null);

  useEffect(() => {
    bottom.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function send(e) {
    e.preventDefault();
    const q = question.trim();
    if (!q || loading) return;
    setQuestion("");
    setError(null);
    setMessages((m) => [...m, { role: "user", content: q }]);
    setLoading(true);
    try {
      const { answer, sources } = await askQuestion(q, sessionId, selected);
      setMessages((m) => [...m, { role: "assistant", content: answer, sources }]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  const canAsk = hasDocuments && selected.length > 0;
  const suggestions = [
    "Summarize the key points",
    "What are the main conclusions?",
    "Explain this document",
  ];

  return (
    <main className="chat">
      <header className="chat-head">
        <div className="chat-status">
          <span className={`status-dot ${canAsk ? "active" : ""}`} />
          <span>{canAsk ? `Searching ${selected.length} document${selected.length > 1 ? "s" : ""}` : "No document selected"}</span>
        </div>
        {messages.length > 0 && (
          <button className="btn ghost" onClick={onClear}>
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M9 7V4h6v3M8 7l1 13h6l1-13"/></svg>
            Clear chat
          </button>
        )}
      </header>

      <div className="thread">
        {messages.length === 0 && (
          <div className="empty">
            <div className="empty-orb" aria-hidden="true">
              <svg viewBox="0 0 24 24"><path d="M4 5h16v12H9l-5 4z"/><path d="M8 9h8M8 13h5"/></svg>
            </div>
            <h2>{hasDocuments ? "What would you like to know?" : "Start with a document"}</h2>
            <p>{hasDocuments ? "Ask a question and get a cited answer from your selected PDFs." : "Upload a PDF, then ask questions in plain language."}</p>
            {hasDocuments && (
              <div className="suggestions">
                {suggestions.map((suggestion) => (
                  <button key={suggestion} type="button" onClick={() => setQuestion(suggestion)}>{suggestion}</button>
                ))}
              </div>
            )}
          </div>
        )}

        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role}`}>
            <p className="bubble">{m.content}</p>
            {m.sources?.length > 0 && (
              <div className="sources">
                <h3>Sources</h3>
                {m.sources.map((s, j) => (
                  <SourceCard key={j} source={s} index={j + 1} />
                ))}
              </div>
            )}
          </div>
        ))}

        {loading && <p className="muted">Searching your documents…</p>}
        {(error || notice) && <p className="alert" role="alert">{error || notice}</p>}
        <div ref={bottom} />
      </div>

      <form className="composer" onSubmit={send}>
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder={canAsk ? "e.g. What is disk scheduling?" : "Upload and select a document first"}
          disabled={!canAsk}
        />
        <button className="btn primary" disabled={!canAsk || loading || !question.trim()}>
          Ask
        </button>
      </form>
    </main>
  );
}
