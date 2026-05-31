import { useState } from "react";
import { api } from "../api/client";

function ManageCards({ deck, onChange }) {
  const [editingId, setEditingId] = useState(null);
  const [editFront, setEditFront] = useState("");
  const [editBack, setEditBack] = useState("");
  const [newFront, setNewFront] = useState("");
  const [newBack, setNewBack] = useState("");
  const [error, setError] = useState("");

  function startEdit(card) {
    setEditingId(card.id);
    setEditFront(card.front);
    setEditBack(card.back);
  }

  async function saveEdit(cardId) {
    setError("");
    try {
      await api.patch(`/flashcards/${cardId}`, { front: editFront, back: editBack });
      setEditingId(null);
      await onChange();
    } catch (err) {
      setError(err.message);
    }
  }

  async function deleteCard(cardId) {
    setError("");
    try {
      await api.del(`/flashcards/${cardId}`);
      await onChange();
    } catch (err) {
      setError(err.message);
    }
  }

  async function addCard() {
    setError("");
    if (!newFront.trim() || !newBack.trim()) {
      setError("Both sides of the card are required.");
      return;
    }
    try {
      await api.post(`/decks/${deck.id}/flashcards`, { front: newFront, back: newBack });
      setNewFront("");
      setNewBack("");
      await onChange();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div>
      {error && <p className="error">{error}</p>}

      {deck.flashcards.map((card) => (
        <div className="manage-card" key={card.id}>
          {editingId === card.id ? (
            <div>
              <label className="label">Front</label>
              <input className="input" value={editFront} onChange={(e) => setEditFront(e.target.value)} />
              <label className="label">Back</label>
              <input className="input" value={editBack} onChange={(e) => setEditBack(e.target.value)} />
              <div className="row-gap" style={{ marginTop: "0.75rem" }}>
                <button className="button" onClick={() => saveEdit(card.id)}>Save</button>
                <button className="button secondary" onClick={() => setEditingId(null)}>Cancel</button>
              </div>
            </div>
          ) : (
            <div>
              <p className="manage-front">{card.front}</p>
              <p className="manage-back">{card.back}</p>
              <div className="row-gap">
                <button className="button secondary" onClick={() => startEdit(card)}>Edit</button>
                <button className="button secondary" onClick={() => deleteCard(card.id)}>Delete</button>
              </div>
            </div>
          )}
        </div>
      ))}

      <div className="card" style={{ marginTop: "1rem" }}>
        <h2>Add a card</h2>
        <label className="label">Front</label>
        <input className="input" value={newFront} onChange={(e) => setNewFront(e.target.value)} placeholder="Question or term" />
        <label className="label">Back</label>
        <input className="input" value={newBack} onChange={(e) => setNewBack(e.target.value)} placeholder="Answer or definition" />
        <button className="button" onClick={addCard}>Add card</button>
      </div>
    </div>
  );
}

export default ManageCards;