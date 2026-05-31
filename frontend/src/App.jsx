import { useState } from "react";
import DocumentInput from "./components/DocumentInput";
import Summarize from "./components/Summarize";
import Quiz from "./components/Quiz";
import Flashcards from "./components/Flashcards";

const TABS = ["Summarize", "Quiz", "Flashcards"];

function App() {
  const [doc, setDoc] = useState(null);
  const [activeTab, setActiveTab] = useState("Summarize");

  return (
    <main className="container">
      <header>
        <h1>AI Study Assistant</h1>
        <p className="subtitle">
          Summarize notes, generate quizzes, and study with flashcards — powered by a local model.
        </p>
      </header>

      <DocumentInput onSaved={setDoc} savedDoc={doc} />

      {doc && (
        <section className="card">
          <nav className="tabs">
            {TABS.map((tab) => (
              <button
                key={tab}
                className={"tab" + (activeTab === tab ? " tab-active" : "")}
                onClick={() => setActiveTab(tab)}
              >
                {tab}
              </button>
            ))}
          </nav>

          {activeTab === "Summarize" && <Summarize key={doc.id} documentId={doc.id} />}
          {activeTab === "Quiz" && <Quiz key={doc.id} documentId={doc.id} />}
          {activeTab === "Flashcards" && <Flashcards key={doc.id} documentId={doc.id} />}
        </section>
      )}
    </main>
  );
}

export default App;