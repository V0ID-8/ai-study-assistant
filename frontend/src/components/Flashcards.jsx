import { useState } from "react";
import { api } from "../api/client";
import StudyMode from "./StudyMode";
import ManageCards from "./ManageCards";

function Flashcards({ documentId }) {
  const [numCards, setNumCards] = useState(5);
  const [deck, setDeck] = useState(null);
  const [mode, setMode] = useState("study");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function generateDeck() {
    setError("");
    setDeck(null);
    setLoading(true);
    try {
      const data = await api.post(`/documents/${documentId}/flashcards?num_cards=${numCards}`);
      setDeck(data);
      setMode("study");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  // Re-fetch the deck from the backend after an edit/add/delete.
  async function refreshDeck() {
    const data = await api.get(`/decks/${deck.id}`);
    setDeck(data);
  }

  return (
    <div>
      <div className="row">
        <div>
          <label className="label">Cards</label>
          <select
            className="select"
            value={numCards}
            onChange={(e) => setNumCards(Number(e.target.value))}
          >
            {[3, 5, 8].map((n) => (
              <option key={n} value={n}>{n}</option>
            ))}
          </select>
        </div>
        <button className="button" onClick={generateDeck} disabled={loading}>
          {loading ? "Generating..." : deck ? "New deck" : "Generate deck"}
        </button>
      </div>

      {error && <p className="error">{error}</p>}
      {loading && (
        <p className="muted">Generating flashcards on the local model. This can take a little while.</p>
      )}

      {deck && (
        <div>
          <nav className="tabs" style={{ marginTop: "1rem" }}>
            <button
              className={"tab" + (mode === "study" ? " tab-active" : "")}
              onClick={() => setMode("study")}
            >
              Study
            </button>
            <button
              className={"tab" + (mode === "manage" ? " tab-active" : "")}
              onClick={() => setMode("manage")}
            >
              Manage cards
            </button>
          </nav>

          {mode === "study" && <StudyMode deck={deck} />}
          {mode === "manage" && <ManageCards deck={deck} onChange={refreshDeck} />}
        </div>
      )}
    </div>
  );
}

export default Flashcards;