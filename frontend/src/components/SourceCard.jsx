import { fileUrl } from "../api.js";

export default function SourceCard({ source, index }) {
  return (
    <details className="source">
      <summary>
        <span className="src-index">{index}</span>
        <span className="src-title">{source.file}</span>
        <span className="src-page">Page {source.page}</span>
      </summary>
      <p className="snippet">
        <mark>{source.text}</mark>
      </p>
      <a href={fileUrl(source.document_id, source.page)} target="_blank" rel="noreferrer">
        Open page {source.page} in the PDF
      </a>
    </details>
  );
}
