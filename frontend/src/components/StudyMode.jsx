import { useEffect, useState } from "react";
import { api } from "../api/client";

const GRADES = ["again", "hard", "good", "easy"];

function StudyMode({ deck }) {
  const [queue, setQueue] = useState([]);
  const [index, setIndex] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadDue() {
    setLoading(true);
    setError("");
    try {
      const cards = await api.get(`/decks/${deck.id}/review`);
      setQueue(cards);
      setIndex(0);
      setFlipped(false);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  // Load the due cards whenever the deck changes.
  useEffect(() => {
    loadDue();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [deck.id]);

  async function grade(g) {
    const card = queue[index];
    try {
      await api.post(`/flashcards/${card.id}/review?grade=${g}`);
    } catch (err) {
      setError(err.message);
      return;
    }
    setFlipped(false);
    setIndex((i) => i + 1);
  }

  if (loading) return <p className="muted">Loading cards...</p>;
  if (error) return <p className="error">{error}</p>;

  if (queue.length === 0) {
    return (
      <p className="muted">
        No cards are due right now. Check back later, or add cards under Manage.
      </p>
    );
  }

  if (index >= queue.length) {
    return (
      <div>
        <p className="muted">Session complete. You reviewed {queue.length} card(s).</p>
        <button className="button" onClick={loadDue}>Study again</button>
      </div>
    );
  }

  const card = queue[index];

  return (
    <div>
      <p className="muted">Card {index + 1} of {queue.length} due</p>

      <div className="flashcard" onClick={() => setFlipped((f) => !f)}>
        <div className="flashcard-label">{flipped ? "Answer" : "Question"}</div>
        <div className="flashcard-text">{flipped ? card.back : card.front}</div>
        {!flipped && <div className="flashcard-hint">Click to reveal the answer</div>}
      </div>

      {flipped && (
        <div className="row-gap" style={{ marginTop: "1rem" }}>
          {GRADES.map((g) => (
            <button key={g} className="button secondary" onClick={() => grade(g)}>
              {g.charAt(0).toUpperCase() + g.slice(1)}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

export default StudyMode;
