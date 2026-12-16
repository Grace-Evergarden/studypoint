import { useEffect, useState } from "react";
import { Alert, Button } from "./ui";

// Shows one card at a time. Click (or Space) to flip, arrows to move,
// and mark each card as "known" or "learning". States are saved by onStateChange.
export default function FlashcardDeck({ cards, onStateChange }) {
  const [filter, setFilter] = useState("all"); // "all" | "learning"
  const [index, setIndex] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const [error, setError] = useState("");

  const visible = filter === "learning" ? cards.filter((c) => c.state === "learning") : cards;
  const card = visible[Math.min(index, visible.length - 1)];
  const knownCount = cards.filter((c) => c.state === "known").length;

  function go(step) {
    if (visible.length === 0) return;
    setFlipped(false);
    setIndex((i) => (i + step + visible.length) % visible.length);
  }

  async function mark(state) {
    setError("");
    const cardId = card.id;
    // Move on straight away. In "learning" mode a card marked known leaves
    // the list, so the next card slides into the same position.
    if (filter === "learning" && state === "known") setFlipped(false);
    else go(1);
    try {
      await onStateChange(cardId, state);
    } catch (err) {
      setError(err.message); // the page has already undone the change
    }
  }

  useEffect(() => {
    function onKey(e) {
      if (e.target.closest("input, textarea, button, select")) return;
      if (e.key === " ") { e.preventDefault(); setFlipped((f) => !f); }
      if (e.key === "ArrowRight") go(1);
      if (e.key === "ArrowLeft") go(-1);
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  return (
    <div className="mx-auto max-w-2xl">
      {/* Progress */}
      <div className="mb-4">
        <div className="mb-1 flex justify-between text-sm">
          <span className="font-medium text-slate-700">{knownCount} of {cards.length} known</span>
          <div className="flex gap-1 rounded-lg bg-slate-100 p-1 text-xs" role="group" aria-label="Filter cards">
            {["all", "learning"].map((f) => (
              <button key={f} onClick={() => { setFilter(f); setIndex(0); setFlipped(false); }}
                aria-pressed={filter === f}
                className={`rounded-md px-2.5 py-1 font-medium ${filter === f ? "bg-white text-slate-900 shadow-sm" : "text-slate-500"}`}>
                {f === "all" ? "All cards" : "Still learning"}
              </button>
            ))}
          </div>
        </div>
        <div className="h-2 overflow-hidden rounded-full bg-slate-200">
          <div className="h-full rounded-full bg-emerald-500 transition-all"
            style={{ width: `${(knownCount / cards.length) * 100}%` }} />
        </div>
      </div>

      {!card ? (
        <div className="rounded-2xl border border-emerald-200 bg-emerald-50 px-6 py-16 text-center">
          <p className="text-3xl" aria-hidden="true">🎉</p>
          <p className="mt-2 font-semibold text-emerald-800">You know every card in this lecture!</p>
          <Button variant="secondary" className="mt-4" onClick={() => setFilter("all")}>Review all cards</Button>
        </div>
      ) : (
        <>
          <button
            type="button"
            onClick={() => setFlipped(!flipped)}
            className="flip-card block h-72 w-full text-left focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 rounded-2xl"
            aria-label={flipped ? "Show question" : "Show answer"}
          >
            <div className={`flip-card-inner relative h-full w-full ${flipped ? "is-flipped" : ""}`}>
              <div className="flip-card-face absolute inset-0 flex flex-col rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                <span className="text-xs font-semibold uppercase tracking-wide text-indigo-600">Question</span>
                <p className="flex flex-1 items-center justify-center text-center text-xl font-medium text-slate-900">
                  {card.question}
                </p>
                <span className="text-center text-xs text-slate-400">Click or press Space to flip</span>
              </div>
              <div className="flip-card-face flip-card-back absolute inset-0 flex flex-col rounded-2xl bg-indigo-600 p-6 text-white shadow-sm">
                <span className="text-xs font-semibold uppercase tracking-wide text-indigo-200">Answer</span>
                <p className="flex flex-1 items-center justify-center text-center text-xl font-medium" data-testid="card-answer">
                  {card.answer}
                </p>
                <span className="text-center text-xs text-indigo-200">
                  {card.state === "known" ? "Marked as known" : "Marked as still learning"}
                </span>
              </div>
            </div>
          </button>

          <div className="mt-3"><Alert>{error}</Alert></div>

          <div className="mt-4 flex items-center justify-between gap-2">
            <Button variant="secondary" onClick={() => go(-1)} aria-label="Previous card">←</Button>
            <span className="text-sm text-slate-500" aria-live="polite">
              Card {Math.min(index, visible.length - 1) + 1} of {visible.length}
            </span>
            <Button variant="secondary" onClick={() => go(1)} aria-label="Next card">→</Button>
          </div>

          <div className="mt-4 grid grid-cols-2 gap-3">
            <Button variant="secondary" className="!py-3" onClick={() => mark("learning")}>
              🔁 Still learning
            </Button>
            <Button className="!bg-emerald-600 !py-3 hover:!bg-emerald-700" onClick={() => mark("known")}>
              ✓ I know this
            </Button>
          </div>
        </>
      )}
    </div>
  );
}
