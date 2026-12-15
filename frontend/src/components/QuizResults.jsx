import { Button, Card } from "./ui";

const LETTERS = ["A", "B", "C", "D"];

function scoreMessage(percentage) {
  if (percentage >= 90) return "Excellent work! 🎉";
  if (percentage >= 70) return "Good job! 👍";
  if (percentage >= 50) return "Not bad — review the explanations below.";
  return "Keep practising — the flashcards will help.";
}

export default function QuizResults({ questions, result, onRetake }) {
  const byId = Object.fromEntries(result.results.map((r) => [r.question_id, r]));
  const percentage = Math.round(result.percentage);

  return (
    <div className="mx-auto max-w-3xl space-y-4">
      <Card className="flex flex-col items-center gap-4 p-6 text-center sm:flex-row sm:text-left">
        <div className={`grid h-24 w-24 shrink-0 place-items-center rounded-full text-2xl font-bold text-white
          ${percentage >= 70 ? "bg-emerald-500" : percentage >= 50 ? "bg-amber-500" : "bg-rose-500"}`}
          data-testid="quiz-score">
          {percentage}%
        </div>
        <div className="flex-1">
          <h2 className="text-xl font-bold text-slate-900">
            You scored {result.score} out of {result.total_questions}
          </h2>
          <p className="text-slate-600">{scoreMessage(percentage)}</p>
        </div>
        <Button onClick={onRetake}>Retake quiz</Button>
      </Card>

      {questions.map((q, qIndex) => {
        const r = byId[q.id];
        if (!r) return null;
        return (
          <Card key={q.id} className={`border-l-4 p-5 ${r.is_correct ? "border-l-emerald-500" : "border-l-rose-500"}`}>
            <div className="mb-3 flex items-start justify-between gap-3">
              <p className="font-medium text-slate-900">
                <span className="mr-2 text-slate-400">{qIndex + 1}.</span>{q.question}
              </p>
              <span className={`shrink-0 rounded-full px-2.5 py-1 text-xs font-semibold
                ${r.is_correct ? "bg-emerald-100 text-emerald-700" : "bg-rose-100 text-rose-700"}`}>
                {r.is_correct ? "Correct" : "Incorrect"}
              </span>
            </div>
            <ul className="grid gap-1.5 text-sm">
              {q.options.map((option, oIndex) => {
                const isCorrect = oIndex === r.correct_option_index;
                const isChosen = oIndex === r.selected_option_index;
                let style = "border-slate-200 text-slate-600";
                if (isCorrect) style = "border-emerald-300 bg-emerald-50 text-emerald-900";
                else if (isChosen) style = "border-rose-300 bg-rose-50 text-rose-900";
                return (
                  <li key={oIndex} className={`flex items-center gap-2 rounded-lg border px-3 py-2 ${style}`}>
                    <span className="font-semibold">{LETTERS[oIndex]}.</span>
                    <span className="flex-1">{option}</span>
                    {isCorrect && <span className="text-xs font-medium">Correct answer</span>}
                    {isChosen && !isCorrect && <span className="text-xs font-medium">Your answer</span>}
                  </li>
                );
              })}
            </ul>
            <p className="mt-3 rounded-lg bg-slate-50 p-3 text-sm text-slate-700">
              <span className="font-semibold">Explanation: </span>{r.explanation}
            </p>
          </Card>
        );
      })}
    </div>
  );
}
