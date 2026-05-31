import { useState } from "react";
import { api } from "../api/client";

function Quiz({ documentId }) {
  const [numQuestions, setNumQuestions] = useState(3);
  const [questionType, setQuestionType] = useState("mixed");
  const [quiz, setQuiz] = useState(null);       // generated quiz with questions
  const [answers, setAnswers] = useState({});   // question_id -> answer
  const [result, setResult] = useState(null);   // score response after submitting
  const [loading, setLoading] = useState(false); // generating
  const [scoring, setScoring] = useState(false); // submitting
  const [error, setError] = useState("");

  async function generateQuiz() {
    setError("");
    setResult(null);
    setAnswers({});
    setQuiz(null);
    setLoading(true);
    try {
      const data = await api.post(
        `/documents/${documentId}/quiz?num_questions=${numQuestions}&question_type=${questionType}`
      );
      setQuiz(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function setAnswer(questionId, value) {
    setAnswers((prev) => ({ ...prev, [questionId]: value }));
  }

  async function submitAnswers() {
    setError("");
    setScoring(true);
    try {
      const payload = {
        answers: quiz.questions.map((q) => ({
          question_id: q.id,
          answer: answers[q.id] || "",
        })),
      };
      const data = await api.post(`/quizzes/${quiz.id}/score`, payload);
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setScoring(false);
    }
  }

  function retake() {
    setResult(null);
    setAnswers({});
  }

  // Find the graded result for a given question.
  function resultFor(questionId) {
    return result?.results.find((r) => r.question_id === questionId);
  }

  return (
    <div>
      <div className="row">
        <div>
          <label className="label">Questions</label>
          <select
            className="select"
            value={numQuestions}
            onChange={(e) => setNumQuestions(Number(e.target.value))}
          >
            {[2, 3, 5].map((n) => (
              <option key={n} value={n}>{n}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="label">Type</label>
          <select
            className="select"
            value={questionType}
            onChange={(e) => setQuestionType(e.target.value)}
          >
            <option value="mixed">Mixed</option>
            <option value="mcq">Multiple choice</option>
            <option value="true_false">True / False</option>
            <option value="short_answer">Short answer</option>
          </select>
        </div>
        <button className="button" onClick={generateQuiz} disabled={loading}>
          {loading ? "Generating..." : quiz ? "New quiz" : "Generate quiz"}
        </button>
      </div>

      {error && <p className="error">{error}</p>}
      {loading && (
        <p className="muted">
          Generating questions on the local model. This can take up to a minute or two.
        </p>
      )}

      {quiz && (
        <div>
          {result && (
            <p className="score">
              Score: {result.score} / {result.total}
            </p>
          )}

          {quiz.questions.map((q, index) => {
            const r = resultFor(q.id);
            const hasOptions = Array.isArray(q.options);
            return (
              <div className="question" key={q.id}>
                <div className="question-prompt">
                  {index + 1}. {q.prompt}
                  {r && (
                    <span className={"badge " + (r.is_correct ? "badge-correct" : "badge-incorrect")}>
                      {r.is_correct ? "Correct" : "Incorrect"}
                    </span>
                  )}
                </div>

                {hasOptions ? (
                  q.options.map((opt) => (
                    <label className="option" key={opt}>
                      <input
                        type="radio"
                        name={`q-${q.id}`}
                        value={opt}
                        checked={answers[q.id] === opt}
                        disabled={!!result}
                        onChange={() => setAnswer(q.id, opt)}
                      />
                      {opt}
                    </label>
                  ))
                ) : (
                  <input
                    className="input"
                    value={answers[q.id] || ""}
                    disabled={!!result}
                    onChange={(e) => setAnswer(q.id, e.target.value)}
                    placeholder="Type your answer"
                  />
                )}

                {r && (
                  <div>
                    {!r.is_correct && (
                      <p className="answer-line">
                        <span className="muted-label">Correct answer:</span> {r.correct_answer}
                      </p>
                    )}
                    <p className="explanation">{r.explanation}</p>
                  </div>
                )}
              </div>
            );
          })}

          {!result ? (
            <button className="button" onClick={submitAnswers} disabled={scoring}>
              {scoring ? "Scoring..." : "Submit answers"}
            </button>
          ) : (
            <div className="row-gap" style={{ marginTop: "1rem" }}>
              <button className="button secondary" onClick={retake}>
                Retake
              </button>
              <button className="button" onClick={generateQuiz}>
                New quiz
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default Quiz;