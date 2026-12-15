import { useEffect, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import { api } from "../api/client";
import { friendlyMessage } from "../api/errors";
import Breadcrumbs from "../components/Breadcrumbs";
import FlashcardDeck from "../components/FlashcardDeck";
import GeneratePanel from "../components/GeneratePanel";
import QuizView from "../components/QuizView";
import SummaryView from "../components/SummaryView";
import { Alert, LoadingBlock } from "../components/ui";

const TABS = [
  { id: "summary", label: "Summary", icon: "📝" },
  { id: "flashcards", label: "Flashcards", icon: "🃏" },
  { id: "quiz", label: "Quiz", icon: "✅" },
];

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

export default function LecturePage() {
  const { courseId, lectureId } = useParams();
  const [searchParams, setSearchParams] = useSearchParams();
  const tab = TABS.some((t) => t.id === searchParams.get("tab")) ? searchParams.get("tab") : "summary";

  const [course, setCourse] = useState(null);
  const [lecture, setLecture] = useState(null);
  const [study, setStudy] = useState(undefined); // undefined = loading, null = not generated yet
  const [pageError, setPageError] = useState("");
  const [generating, setGenerating] = useState(false);
  const [generateError, setGenerateError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const [courses, lectures] = await Promise.all([api.listCourses(), api.listLectures(courseId)]);
        const found = lectures.find((l) => String(l.id) === lectureId);
        if (!found) return setPageError("This lecture could not be found.");
        setCourse(courses.find((c) => String(c.id) === courseId));
        setLecture(found);
        setStudy(found.has_study_materials ? await api.getStudy(lectureId) : null);
      } catch (err) {
        setPageError(friendlyMessage(err));
      }
    }
    load();
  }, [courseId, lectureId]);

  async function generate() {
    setGenerating(true);
    setGenerateError("");
    try {
      setStudy(await api.generateStudy(lectureId));
    } catch (err) {
      if (err.code === "GENERATION_IN_PROGRESS") {
        // Another request (e.g. another tab) is already generating; wait for it to finish.
        try {
          setStudy(await waitForMaterials(lectureId));
        } catch {
          setGenerateError(friendlyMessage(err));
        }
      } else {
        setGenerateError(friendlyMessage(err));
      }
    } finally {
      setGenerating(false);
    }
  }

  // Optimistic update: change the card at once, undo if saving fails.
  async function changeCardState(cardId, state) {
    const previous = study.flashcards.find((c) => c.id === cardId).state;
    const setState = (value) =>
      setStudy((s) => ({ ...s, flashcards: s.flashcards.map((c) => (c.id === cardId ? { ...c, state: value } : c)) }));
    setState(state);
    try {
      await api.setFlashcardState(cardId, state);
    } catch (err) {
      setState(previous);
      throw new Error(friendlyMessage(err), { cause: err });
    }
  }

  if (pageError) {
    return (
      <div className="space-y-4">
        <Alert>{pageError}</Alert>
        <Link to={`/courses/${courseId}`} className="text-sm font-medium text-indigo-600">← Back to course</Link>
      </div>
    );
  }
  if (!lecture || study === undefined) return <LoadingBlock label="Loading lecture..." />;

  return (
    <div>
      <Breadcrumbs items={[
        { label: "My courses", to: "/courses" },
        { label: course?.name || "Course", to: `/courses/${courseId}` },
        { label: lecture.title },
      ]} />
      <h1 className="mb-6 text-2xl font-bold text-slate-900 break-words">{lecture.title}</h1>

      {!study ? (
        <GeneratePanel generating={generating} error={generateError} onGenerate={generate} />
      ) : (
        <>
          <div role="tablist" aria-label="Study materials" className="mb-6 flex gap-1 rounded-xl bg-slate-200/70 p-1 sm:inline-flex">
            {TABS.map((t) => {
              const count = t.id === "flashcards" ? study.flashcards.length : t.id === "quiz" ? study.quiz_questions.length : null;
              return (
                <button key={t.id} role="tab" aria-selected={tab === t.id}
                  onClick={() => setSearchParams({ tab: t.id }, { replace: true })}
                  className={`flex flex-1 items-center justify-center gap-1.5 whitespace-nowrap rounded-lg px-2 py-2 text-sm font-medium transition sm:flex-none sm:gap-2 sm:px-4
                    ${tab === t.id ? "bg-white text-slate-900 shadow-sm" : "text-slate-600 hover:text-slate-900"}`}>
                  <span aria-hidden="true" className="hidden sm:inline">{t.icon}</span>
                  {t.label}
                  {count !== null && <span className="rounded-full bg-slate-100 px-1.5 text-xs text-slate-500">{count}</span>}
                </button>
              );
            })}
          </div>

          <div role="tabpanel">
            {tab === "summary" && <SummaryView summary={study.summary} />}
            {tab === "flashcards" && <FlashcardDeck cards={study.flashcards} onStateChange={changeCardState} />}
            {tab === "quiz" && (
              <QuizView questions={study.quiz_questions} onSubmit={(answers) => api.submitAttempt(lectureId, answers)} />
            )}
          </div>
        </>
      )}
    </div>
  );
}

// Polls the study endpoint every 5 seconds for up to about a minute (the backend timeout).
async function waitForMaterials(lectureId) {
  for (let i = 0; i < 13; i++) {
    await sleep(5000);
    try {
      return await api.getStudy(lectureId);
    } catch (err) {
      if (err.code !== "STUDY_MATERIALS_NOT_FOUND") throw err;
    }
  }
  throw new Error("timeout");
}
