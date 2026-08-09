import { useState } from "react";
import { summarizeDocument, askDocument } from "../api";

export default function DocumentView({ document, onSummaryUpdated }) {
  const [summarizing, setSummarizing] = useState(false);
  const [question, setQuestion] = useState("");
  const [asking, setAsking] = useState(false);
  const [qa, setQa] = useState([]); // {question, answer}
  const [error, setError] = useState(null);

  if (!document) {
    return <p className="muted">Select a document to view details.</p>;
  }

  async function handleSummarize() {
    setSummarizing(true);
    setError(null);
    try {
      const res = await summarizeDocument(document.id);
      onSummaryUpdated(document.id, res.summary);
    } catch (err) {
      setError(err.message);
    } finally {
      setSummarizing(false);
    }
  }

  async function handleAsk(e) {
    e.preventDefault();
    if (!question.trim()) return;
    setAsking(true);
    setError(null);
    const q = question;
    setQuestion("");
    try {
      const res = await askDocument(document.id, q);
      setQa((prev) => [...prev, { question: q, answer: res.answer }]);
    } catch (err) {
      setError(err.message);
    } finally {
      setAsking(false);
    }
  }

  return (
    <div className="doc-view">
      <h2>{document.filename}</h2>

      <section>
        <div className="section-header">
          <h3>Summary</h3>
          <button onClick={handleSummarize} disabled={summarizing}>
            {summarizing ? "Summarizing…" : document.summary ? "Re-summarize" : "Summarize"}
          </button>
        </div>
        {document.summary ? (
          <p className="summary-text">{document.summary}</p>
        ) : (
          <p className="muted">No summary yet.</p>
        )}
      </section>

      <section>
        <h3>Ask a question</h3>
        <form onSubmit={handleAsk} className="ask-form">
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="What does this document say about…?"
          />
          <button type="submit" disabled={asking}>
            {asking ? "Thinking…" : "Ask"}
          </button>
        </form>
        <div className="qa-list">
          {qa.map((item, i) => (
            <div key={i} className="qa-item">
              <p className="qa-question">Q: {item.question}</p>
              <p className="qa-answer">{item.answer}</p>
            </div>
          ))}
        </div>
      </section>

      {error && <p className="error-text">{error}</p>}
    </div>
  );
}
