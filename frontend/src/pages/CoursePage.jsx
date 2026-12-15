import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api/client";
import { friendlyMessage } from "../api/errors";
import { formatDate } from "../utils/format";
import Breadcrumbs from "../components/Breadcrumbs";
import UploadPanel from "../components/UploadPanel";
import { Alert, Card, EmptyState, LoadingBlock } from "../components/ui";

export default function CoursePage() {
  const { courseId } = useParams();
  const [course, setCourse] = useState(null);
  const [lectures, setLectures] = useState(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    // There is no GET /courses/{id}, so the name comes from the course list.
    Promise.all([api.listCourses(), api.listLectures(courseId)])
      .then(([courses, lectureList]) => {
        setCourse(courses.find((c) => String(c.id) === courseId) || { name: "Course" });
        setLectures(lectureList);
      })
      .catch((err) => setError(friendlyMessage(err)));
  }, [courseId]);

  async function handleUpload(file) {
    const lecture = await api.uploadLecture(courseId, file);
    setLectures((list) => [...list, lecture]);
    setSuccess(`"${lecture.title}" was uploaded. Open it to generate study materials.`);
  }

  if (error) {
    return (
      <div className="space-y-4">
        <Alert>{error}</Alert>
        <Link to="/courses" className="text-sm font-medium text-indigo-600">← Back to my courses</Link>
      </div>
    );
  }
  if (!lectures) return <LoadingBlock label="Loading lectures..." />;

  return (
    <div>
      <Breadcrumbs items={[{ label: "My courses", to: "/courses" }, { label: course.name }]} />
      <h1 className="mb-6 text-2xl font-bold text-slate-900 break-words">{course.name}</h1>

      <div className="grid gap-6 lg:grid-cols-3">
        <section className="lg:col-span-2" aria-label="Lectures">
          <div className="mb-3"><Alert type="success">{success}</Alert></div>
          {lectures.length === 0 ? (
            <EmptyState icon="🗂️" title="No lectures yet" text="Upload a lecture PDF to start generating summaries, flashcards and quizzes." />
          ) : (
            <Card>
              <ul className="divide-y divide-slate-100">
                {lectures.map((lecture) => (
                  <li key={lecture.id}>
                    <Link to={`/courses/${courseId}/lectures/${lecture.id}`}
                      className="flex items-center justify-between gap-4 px-5 py-4 hover:bg-slate-50">
                      <div className="min-w-0">
                        <p className="truncate font-medium text-slate-900">{lecture.title}</p>
                        <p className="text-xs text-slate-500">
                          {lecture.original_filename} · {formatDate(lecture.created_at)}
                        </p>
                      </div>
                      {lecture.has_study_materials ? (
                        <span className="shrink-0 rounded-full bg-emerald-100 px-2.5 py-1 text-xs font-medium text-emerald-700">
                          Ready to study
                        </span>
                      ) : (
                        <span className="shrink-0 rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-600">
                          Not generated
                        </span>
                      )}
                    </Link>
                  </li>
                ))}
              </ul>
            </Card>
          )}
        </section>

        <aside>
          <UploadPanel onUpload={handleUpload} />
        </aside>
      </div>
    </div>
  );
}
