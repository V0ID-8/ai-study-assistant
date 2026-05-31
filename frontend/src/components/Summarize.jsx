import { useState } from "react";
import { api } from "../api/client";

// Renders text, turning **bold** markers from the model into <strong>.
function renderWithBold(text) {
  // Splitting on a capturing group keeps the captured (bold) parts in the array.
  const parts = text.split(/\*\*(.+?)\*\*/g);
  return parts.map((part, i) =>
    i % 2 === 1 ? <strong key={i}>{part}</strong> : <span key={i}>{part}</span>
  );
}

function Summarize({ documentId }) {
  const [length, setLength] = useState("medium");
  const [summary, setSummary] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSummarize() {
    setError("");
    setSummary("");
    setLoading(true);
    try {
      const result = await api.post(`/documents/${documentId}/summarize?length=${length}`);
      setSummary(result.summary);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <div className="row">
        <div>
          <label className="label">Length</label>
          <select className="select" value={length} onChange={(e) => setLength(e.target.value)}>
            <option value="short">Short</option>
            <option value="medium">Medium</option>
            <option value="long">Long</option>
          </select>
        </div>
        <button className="button" onClick={handleSummarize} disabled={loading}>
          {loading ? "Summarizing..." : "Summarize"}
        </button>
      </div>

      {error && <p className="error">{error}</p>}
      {loading && (
        <p className="muted">The local model is working. The first run can take a little longer.</p>
      )}
      {summary && <div className="output">{renderWithBold(summary)}</div>}
    </div>
  );
}

export default Summarize;