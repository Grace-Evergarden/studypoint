import { Card } from "./ui";

export default function SummaryView({ summary }) {
  // The AI returns plain text; keep paragraphs if it sent any.
  const paragraphs = summary.split(/\n\s*\n/).filter((p) => p.trim());
  const words = summary.trim().split(/\s+/).length;

  return (
    <Card className="p-6 sm:p-8">
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-lg font-semibold text-slate-900">Lecture summary</h2>
        <span className="text-xs text-slate-500">{words} words · ~{Math.max(1, Math.round(words / 200))} min read</span>
      </div>
      <div className="space-y-4 leading-relaxed text-slate-700">
        {paragraphs.map((p, i) => <p key={i} className="whitespace-pre-line">{p}</p>)}
      </div>
    </Card>
  );
}
