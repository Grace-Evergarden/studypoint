import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import { friendlyMessage, withFriendlyError } from "../api/errors";
import { formatDate } from "../utils/format";
import { Alert, Button, Card, EmptyState, LoadingBlock } from "../components/ui";
import { CourseNameDialog, DeleteCourseDialog } from "../components/CourseDialogs";

const COLORS = ["bg-indigo-500", "bg-emerald-500", "bg-amber-500", "bg-rose-500", "bg-sky-500", "bg-violet-500"];

export default function CoursesPage() {
  const [courses, setCourses] = useState(null);
  const [error, setError] = useState("");
  const [dialog, setDialog] = useState(null); // { type: "create" | "rename" | "delete", course? }

  useEffect(() => {
    api.listCourses().then(setCourses).catch((err) => setError(friendlyMessage(err)));
  }, []);

  // Dialog actions throw an Error with a readable message so the dialog can show it.
  const createCourse = withFriendlyError(async (name) => {
    const course = await api.createCourse(name);
    setCourses((list) => [...list, course]);
    setDialog(null);
  });

  const renameCourse = withFriendlyError(async (name) => {
    const updated = await api.renameCourse(dialog.course.id, name);
    setCourses((list) => list.map((c) => (c.id === updated.id ? updated : c)));
    setDialog(null);
  });

  const deleteCourse = withFriendlyError(async () => {
    await api.deleteCourse(dialog.course.id);
    setCourses((list) => list.filter((c) => c.id !== dialog.course.id));
    setDialog(null);
  });

  return (
    <div>
      <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">My courses</h1>
          <p className="text-sm text-slate-500">Organize your lectures by course.</p>
        </div>
        <Button onClick={() => setDialog({ type: "create" })}>+ New course</Button>
      </div>

      <Alert>{error}</Alert>

      {!courses && !error && <LoadingBlock label="Loading courses..." />}

      {courses?.length === 0 && (
        <EmptyState icon="📚" title="No courses yet" text="Create your first course, then upload lecture PDFs to it.">
          <Button onClick={() => setDialog({ type: "create" })}>Create a course</Button>
        </EmptyState>
      )}

      {courses?.length > 0 && (
        <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {courses.map((course, i) => (
            <li key={course.id}>
              <Card className="group flex h-full flex-col overflow-hidden transition hover:shadow-md">
                <div className={`h-2 ${COLORS[i % COLORS.length]}`} />
                <Link to={`/courses/${course.id}`} className="flex-1 p-5">
                  <h2 className="text-lg font-semibold text-slate-900 group-hover:text-indigo-700 break-words">
                    {course.name}
                  </h2>
                  <p className="mt-1 text-xs text-slate-500">Created {formatDate(course.created_at)}</p>
                </Link>
                <div className="flex justify-end gap-1 border-t border-slate-100 px-3 py-2">
                  <Button variant="ghost" className="!px-3 !py-1.5" aria-label={`Rename ${course.name}`}
                    onClick={() => setDialog({ type: "rename", course })}>
                    Rename
                  </Button>
                  <Button variant="ghost" className="!px-3 !py-1.5 hover:!text-rose-600" aria-label={`Delete ${course.name}`}
                    onClick={() => setDialog({ type: "delete", course })}>
                    Delete
                  </Button>
                </div>
              </Card>
            </li>
          ))}
        </ul>
      )}

      {dialog?.type === "create" && (
        <CourseNameDialog title="New course" submitLabel="Create course" onSubmit={createCourse} onClose={() => setDialog(null)} />
      )}
      {dialog?.type === "rename" && (
        <CourseNameDialog title="Rename course" submitLabel="Save" initialName={dialog.course.name}
          onSubmit={renameCourse} onClose={() => setDialog(null)} />
      )}
      {dialog?.type === "delete" && (
        <DeleteCourseDialog course={dialog.course} onConfirm={deleteCourse} onClose={() => setDialog(null)} />
      )}
    </div>
  );
}
