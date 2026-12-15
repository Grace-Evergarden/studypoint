import { useState } from "react";
import { friendlyMessage } from "../api/errors";
import { Alert, Button, Card } from "./ui";
import QuizResults from "./QuizResults";

const LETTERS = ["A", "B", "C", "D"];

// The quiz never knows the correct answers. They come back from the
// server only after submitting, together with the server-calculated score.
export default function QuizView({ questions, onSubmit }) {
  const [answers, setAnswers] = useState({}); // questionId -> option index
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const answeredCount = Object.keys(answers).length;
  const allAnswered = answeredCount === questions.length;

  async function handleSubmit(event) {
    event.preventDefault();
    if (!allAnswered) return setError("Please answer every question before submitting.");
    setSubmitting(true);
    setError("");
    try {
      const payload = questions.map((q) => ({ question_id: q.id, selected_option_index: answers[q.id] }));
      setResult(await onSubmit(payload));
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (err) {
      setError(friendlyMessage(err));
    } finally {
      setSubmitting(false);
    }
  }

  function retake() {
    setAnswers({});
    setResult(null);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  if (result) return <QuizResults questions={questions} result={result} onRetake={retake} />;

  return (
    <form onSubmit={handleSubmit} className="mx-auto max-w-3xl space-y-4">
      {questions.map((q, qIndex) => (
        <Card key={q.id} className="p-5 sm:p-6">
          <fieldset>
            <legend className="mb-4 font-medium text-slate-900">
              <span className="mr-2 text-indigo-600">{qIndex + 1}.</span>
              {q.question}
            </legend>
            <div className="grid gap-2">
              {q.options.map((option, oIndex) => {
                const selected = answers[q.id] === oIndex;
                return (
                  <label key={oIndex}
                    className={`flex cursor-pointer items-center gap-3 rounded-xl border px-4 py-3 text-sm transition
                      ${selected ? "border-indigo-500 bg-indigo-50 ring-1 ring-indigo-500" : "border-slate-200 hover:bg-slate-50"}`}>
                    <input type="radio" name={`question-${q.id}`} className="sr-only" checked={selected}
                      onChange={() => setAnswers({ ...answers, [q.id]: oIndex })} />
                    <span className={`grid h-7 w-7 shrink-0 place-items-center rounded-full text-xs font-semibold
                      ${selected ? "bg-indigo-600 text-white" : "bg-slate-100 text-slate-600"}`}>
                      {LETTERS[oIndex]}
                    </span>
                    <span className="text-slate-800">{option}</span>
                  </label>
                );
              })}
            </div>
          </fieldset>
        </Card>
      ))}

      <div className="sticky bottom-4 rounded-2xl border border-slate-200 bg-white/95 p-4 shadow-lg backdrop-blur">
        <Alert>{error}</Alert>
        <div className="mt-0 flex items-center justify-between gap-4">
          <span className="text-sm text-slate-600">{answeredCount} of {questions.length} answered</span>
          <Button type="submit" loading={submitting} disabled={!allAnswered}>Submit quiz</Button>
        </div>
      </div>
    </form>
  );
}
