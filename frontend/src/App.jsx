import { useEffect, useState } from "react";
import { api } from "./api/client";

function App() {
  const [status, setStatus] = useState("checking...");

  // On first render, ask the backend if it is alive.
  useEffect(() => {
    api
      .get("/health")
      .then((data) => setStatus(data.status === "ok" ? "connected" : "unexpected response"))
      .catch((err) => setStatus(`not connected (${err.message})`));
  }, []);

  return (
    <main style={{ maxWidth: 720, margin: "3rem auto", padding: "0 1rem" }}>
      <h1>AI Study Assistant</h1>
      <p>
        Backend status: <strong>{status}</strong>
      </p>
    </main>
  );
}

export default App;