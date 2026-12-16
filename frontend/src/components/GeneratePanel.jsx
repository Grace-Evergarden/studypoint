import { Alert, Button, Card, Spinner } from "./ui";

export default function GeneratePanel({ generating, error, onGenerate }) {
  return (
    <Card className="mx-auto max-w-xl px-6 py-12 text-center">
      <div className="text-4xl" aria-hidden="true">✨</div>
      <h2 className="mt-3 text-lg font-semibold text-slate-900">Generate study materials</h2>
      <p className="mx-auto mt-1 max-w-sm text-sm text-slate-500">
        StudyPoint's AI will read this lecture and create a summary, flashcards and a multiple-choice quiz.
      </p>
      <div className="mt-4 text-left"><Alert>{error}</Alert></div>
      {generating ? (
        <div className="mt-6 flex flex-col items-center gap-2 text-indigo-600">
          <Spinner label="Generating... this can take up to a minute." />
        </div>
      ) : (
        <Button className="mt-6" onClick={onGenerate}>{error ? "Try again" : "Generate with AI"}</Button>
      )}
    </Card>
  );
}
