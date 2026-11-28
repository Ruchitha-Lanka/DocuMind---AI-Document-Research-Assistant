import { useRef } from "react";

export default function Sidebar({ documents, selected, onToggle, onUpload, onDelete, uploading }) {
  const input = useRef(null);

  function pick(e) {
    const files = Array.from(e.target.files);
    if (files.length) onUpload(files);
    e.target.value = "";
  }

  return (
    <aside className="sidebar">
      <div className="brand">
        <span className="brand-mark" aria-hidden="true">
          <svg viewBox="0 0 24 24"><path d="M7 3.5h7l3 3v14H7z"/><path d="M14 3.5v4h4M10 12h4M10 16h4"/></svg>
        </span>
        <span>DocuMind</span>
      </div>
      <p className="tagline">Your documents, ready to answer.</p>

      <input ref={input} type="file" accept=".pdf" multiple hidden onChange={pick} />
      <button className="upload-btn" onClick={() => input.current.click()} disabled={uploading}>
        <span className="upload-icon" aria-hidden="true">
          <svg viewBox="0 0 24 24"><path d="M12 16V4M7.5 8.5 12 4l4.5 4.5M5 14v5h14v-5"/></svg>
        </span>
        <span>{uploading ? "Indexing documents…" : "Upload PDFs"}</span>
      </button>

      <div className="section-heading">
        <h2 className="section">Library</h2>
        {documents.length > 0 && <span className="doc-count">{selected.length}/{documents.length}</span>}
      </div>
      {documents.length === 0 && (
        <div className="empty-library">
          <span className="empty-library-icon" aria-hidden="true">PDF</span>
          <p>No documents yet</p>
          <span>Upload a text-based PDF to begin.</span>
        </div>
      )}
      <ul className="docs">
        {documents.map((d) => (
          <li key={d.id} className={selected.includes(d.id) ? "is-selected" : ""}>
            <label title={d.name}>
              <input type="checkbox" checked={selected.includes(d.id)} onChange={() => onToggle(d.id)} aria-label={`Search ${d.name}`} />
              <span className="pdf-icon" aria-hidden="true">PDF</span>
              <span className="doc-copy">
              <span className="doc-name">{d.name}</span>
              <span className="doc-meta">{d.pages} pages</span>
              </span>
            </label>
            <button className="icon" aria-label={`Remove ${d.name}`} onClick={() => onDelete(d.id)}>
              <svg viewBox="0 0 24 24"><path d="M4 7h16M9 7V4h6v3M8 7l1 13h6l1-13"/></svg>
            </button>
          </li>
        ))}
      </ul>
    </aside>
  );
}
