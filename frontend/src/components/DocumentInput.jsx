import { useState } from "react";
import { api } from "../api/client";

// Lets the user paste study material and save it as a document.
// On success, the saved document is lifted up to the parent via onSaved.
function DocumentInput({ onSaved, savedDoc }) {
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  async function handleSave() {
    setError("");
    if (!title.trim() || !content.trim()) {
      setError("Please add a title and some notes.");
      return;
    }
    setSaving(true);
    try {
      const doc = await api.post("/documents/", { title, content });
      onSaved(doc);
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <section className="card">
      <h2>Your notes</h2>

      <label className="label">Title</label>
      <input
        className="input"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        placeholder="e.g. Photosynthesis"
      />

      <label className="label">Notes</label>
      <textarea
        className="textarea"
        rows={8}
        value={content}
        onChange={(e) => setContent(e.target.value)}
        placeholder="Paste your study material here..."
      />

      {error && <p className="error">{error}</p>}

      <button className="button" onClick={handleSave} disabled={saving}>
        {saving ? "Saving..." : savedDoc ? "Save as new notes" : "Save notes"}
      </button>

      {savedDoc && (
        <p className="muted">
          Saved: "{savedDoc.title}" (id {savedDoc.id}). Use the tabs below.
        </p>
      )}
    </section>
  );
}

export default DocumentInput;