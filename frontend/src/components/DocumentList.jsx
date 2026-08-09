export default function DocumentList({ documents, selectedId, onSelect, onDelete }) {
  if (documents.length === 0) {
    return <p className="muted">No documents yet. Upload a PDF to get started.</p>;
  }

  return (
    <ul className="doc-list">
      {documents.map((doc) => (
        <li
          key={doc.id}
          className={doc.id === selectedId ? "active" : ""}
          onClick={() => onSelect(doc.id)}
        >
          <div className="doc-row">
            <span className="doc-name">{doc.filename}</span>
            <button
              className="delete-btn"
              onClick={(e) => {
                e.stopPropagation();
                onDelete(doc.id);
              }}
              aria-label={`Delete ${doc.filename}`}
            >
              ×
            </button>
          </div>
          <span className="doc-meta">{doc.char_count.toLocaleString()} chars</span>
        </li>
      ))}
    </ul>
  );
}
