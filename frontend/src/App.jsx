import { useEffect, useState } from "react";
import UploadBox from "./components/UploadBox.jsx";
import DocumentList from "./components/DocumentList.jsx";
import DocumentView from "./components/DocumentView.jsx";
import { listDocuments, getDocument, deleteDocument, searchDocuments } from "./api";

export default function App() {
  const [documents, setDocuments] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [selectedDoc, setSelectedDoc] = useState(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState(null);

  useEffect(() => {
    refreshList();
  }, []);

  useEffect(() => {
    if (selectedId) {
      getDocument(selectedId).then(setSelectedDoc).catch(() => setSelectedDoc(null));
    } else {
      setSelectedDoc(null);
    }
  }, [selectedId]);

  async function refreshList() {
    const docs = await listDocuments();
    setDocuments(docs);
  }

  function handleUploaded(doc) {
    setDocuments((prev) => [doc, ...prev]);
    setSelectedId(doc.id);
  }

  async function handleDelete(id) {
    await deleteDocument(id);
    setDocuments((prev) => prev.filter((d) => d.id !== id));
    if (selectedId === id) setSelectedId(null);
  }

  function handleSummaryUpdated(id, summary) {
    setDocuments((prev) => prev.map((d) => (d.id === id ? { ...d, summary } : d)));
    setSelectedDoc((prev) => (prev && prev.id === id ? { ...prev, summary } : prev));
  }

  async function handleSearch(e) {
    e.preventDefault();
    if (!searchQuery.trim()) {
      setSearchResults(null);
      return;
    }
    const res = await searchDocuments(searchQuery);
    setSearchResults(res.results);
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>AI-Powered Research Assistant</h1>
        <form onSubmit={handleSearch} className="search-form">
          <input
            type="text"
            placeholder="Search across all documents…"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
          <button type="submit">Search</button>
        </form>
      </header>

      <div className="app-body">
        <aside className="sidebar">
          <UploadBox onUploaded={handleUploaded} />
          <DocumentList
            documents={documents}
            selectedId={selectedId}
            onSelect={setSelectedId}
            onDelete={handleDelete}
          />
        </aside>

        <main className="main-panel">
          {searchResults ? (
            <div className="search-results">
              <div className="section-header">
                <h3>Results for "{searchQuery}"</h3>
                <button onClick={() => setSearchResults(null)}>Clear</button>
              </div>
              {searchResults.length === 0 && <p className="muted">No matches found.</p>}
              {searchResults.map((r) => (
                <div
                  key={r.id}
                  className="search-result-item"
                  onClick={() => {
                    setSelectedId(r.id);
                    setSearchResults(null);
                  }}
                >
                  <p className="doc-name">{r.filename}</p>
                  <p className="muted">…{r.snippet}…</p>
                </div>
              ))}
            </div>
          ) : (
            <DocumentView document={selectedDoc} onSummaryUpdated={handleSummaryUpdated} />
          )}
        </main>
      </div>
    </div>
  );
}
