import { useState } from "react";
import { MAX_COURSE_NAME, validateCourseName } from "../utils/validation";
import { Alert, Button, Modal, TextField } from "./ui";

// Used for both "New course" and "Rename course".
export function CourseNameDialog({ title, initialName = "", submitLabel, onSubmit, onClose }) {
  const [name, setName] = useState(initialName);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    const problem = validateCourseName(name);
    if (problem) return setError(problem);
    setSaving(true);
    try {
      await onSubmit(name.trim());
    } catch (err) {
      setError(err.message);
      setSaving(false);
    }
  }

  return (
    <Modal title={title} onClose={onClose}>
      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        <TextField id="course-name" label="Course name" autoFocus maxLength={MAX_COURSE_NAME}
          placeholder="e.g. Database Systems" value={name} onChange={(e) => setName(e.target.value)} error={error} />
        <div className="flex justify-end gap-2">
          <Button type="button" variant="secondary" onClick={onClose}>Cancel</Button>
          <Button type="submit" loading={saving}>{submitLabel}</Button>
        </div>
      </form>
    </Modal>
  );
}

export function DeleteCourseDialog({ course, onConfirm, onClose }) {
  const [error, setError] = useState("");
  const [deleting, setDeleting] = useState(false);

  async function handleDelete() {
    setDeleting(true);
    try {
      await onConfirm();
    } catch (err) {
      setError(err.message);
      setDeleting(false);
    }
  }

  return (
    <Modal title="Delete course?" onClose={onClose}>
      <p className="text-sm text-slate-600">
        <strong>{course.name}</strong> and all of its lectures, flashcards and quiz results will be permanently deleted.
      </p>
      <div className="mt-3"><Alert>{error}</Alert></div>
      <div className="mt-5 flex justify-end gap-2">
        <Button variant="secondary" onClick={onClose}>Cancel</Button>
        <Button variant="danger" loading={deleting} onClick={handleDelete}>Delete course</Button>
      </div>
    </Modal>
  );
}
