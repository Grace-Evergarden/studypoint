// One function per endpoint in docs/API.md.
// When mock mode is on, the same functions are served by mockApi instead.

import { USE_MOCKS } from "./config";
import { request } from "./http";
import { mockApi } from "./mock";

const realApi = {
  register: (email, password) =>
    request("/auth/register", { method: "POST", body: { email, password }, auth: false }),
  login: (email, password) =>
    request("/auth/login", { method: "POST", body: { email, password }, auth: false }),

  listCourses: () => request("/courses"),
  createCourse: (name) => request("/courses", { method: "POST", body: { name } }),
  renameCourse: (id, name) => request(`/courses/${id}`, { method: "PATCH", body: { name } }),
  deleteCourse: (id) => request(`/courses/${id}`, { method: "DELETE" }),

  listLectures: (courseId) => request(`/courses/${courseId}/lectures`),
  uploadLecture: (courseId, file) => {
    const form = new FormData();
    form.append("file", file);
    return request(`/courses/${courseId}/lectures`, { method: "POST", body: form });
  },

  generateStudy: (lectureId) => request(`/lectures/${lectureId}/generate`, { method: "POST" }),
  getStudy: (lectureId) => request(`/lectures/${lectureId}/study`),
  setFlashcardState: (flashcardId, state) =>
    request(`/flashcards/${flashcardId}/state`, { method: "PATCH", body: { state } }),
  submitAttempt: (lectureId, answers) =>
    request(`/lectures/${lectureId}/attempts`, { method: "POST", body: { answers } }),

  health: () => request("/health", { auth: false }),
};

export const api = USE_MOCKS ? mockApi : realApi;
