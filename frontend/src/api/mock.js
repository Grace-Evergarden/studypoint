// In-memory fake backend that follows docs/API.md.
// It lets the frontend be developed and demonstrated without FastAPI running.
// This is NOT a real AI integration: generated materials come from fixtures.

import { ApiError } from "./errors";
import { DEMO_EMAIL, DEMO_PASSWORD, sampleMaterials } from "./fixtures";

const wait = (ms = 250) => new Promise((resolve) => setTimeout(resolve, ms));
const now = () => new Date().toISOString();

function createStore() {
  const store = {
    nextId: 100,
    users: [{ id: 1, email: DEMO_EMAIL, password: DEMO_PASSWORD, created_at: now() }],
    courses: [
      { id: 1, name: "Database Systems", created_at: now() },
      { id: 2, name: "Software Engineering", created_at: now() },
    ],
    lectures: [
      { id: 1, course_id: 1, title: "Introduction to Databases", original_filename: "Introduction to Databases.pdf", created_at: now() },
      { id: 2, course_id: 1, title: "Normalization", original_filename: "Normalization.pdf", created_at: now() },
    ],
    materials: {}, // lectureId -> { summary, flashcards, quiz_questions }
    attempts: 0,
  };
  saveMaterials(store, 1);
  return store;
}

function saveMaterials(store, lectureId) {
  store.materials[lectureId] = {
    summary: sampleMaterials.summary,
    flashcards: sampleMaterials.flashcards.map((card) => ({ ...card, id: store.nextId++, state: "learning" })),
    quiz_questions: sampleMaterials.quiz_questions.map((q) => ({ ...q, id: store.nextId++ })),
  };
}

let db = createStore();

// Used by tests to start from a clean state.
export function resetMockStore() {
  db = createStore();
}

function findCourse(id) {
  const course = db.courses.find((c) => c.id === Number(id));
  if (!course) throw new ApiError(404, "COURSE_NOT_FOUND", "Course not found.");
  return course;
}

function findLecture(id) {
  const lecture = db.lectures.find((l) => l.id === Number(id));
  if (!lecture) throw new ApiError(404, "LECTURE_NOT_FOUND", "Lecture not found.");
  return lecture;
}

function lectureView(lecture) {
  return { ...lecture, has_study_materials: Boolean(db.materials[lecture.id]) };
}

// Public study view: answer keys and explanations are removed, like the real API.
function studyView(lectureId) {
  const m = db.materials[lectureId];
  return {
    lecture_id: Number(lectureId),
    summary: m.summary,
    flashcards: m.flashcards.map(({ id, question, answer, state }) => ({ id, question, answer, state })),
    quiz_questions: m.quiz_questions.map(({ id, question, options }) => ({ id, question, options })),
  };
}

export const mockApi = {
  async register(email, password) {
    await wait();
    email = email.trim().toLowerCase();
    if (password.length < 8) throw new ApiError(422, "INVALID_REQUEST", "Password too short.");
    if (db.users.some((u) => u.email === email)) {
      throw new ApiError(409, "EMAIL_ALREADY_REGISTERED", "Email is already registered.");
    }
    const user = { id: db.nextId++, email, password, created_at: now() };
    db.users.push(user);
    return { id: user.id, email, created_at: user.created_at };
  },

  async login(email, password) {
    await wait();
    const user = db.users.find((u) => u.email === email.trim().toLowerCase());
    if (!user || user.password !== password) {
      throw new ApiError(401, "INVALID_CREDENTIALS", "Invalid credentials.");
    }
    return { access_token: `mock-token-${user.id}`, token_type: "bearer", expires_in: 3600 };
  },

  async listCourses() {
    await wait();
    return db.courses.map((c) => ({ ...c }));
  },

  async createCourse(name) {
    await wait();
    const course = { id: db.nextId++, name: name.trim(), created_at: now() };
    db.courses.push(course);
    return { ...course };
  },

  async renameCourse(id, name) {
    await wait();
    const course = findCourse(id);
    course.name = name.trim();
    return { ...course };
  },

  async deleteCourse(id) {
    await wait();
    findCourse(id);
    db.courses = db.courses.filter((c) => c.id !== Number(id));
    db.lectures = db.lectures.filter((l) => l.course_id !== Number(id));
    return null;
  },

  async listLectures(courseId) {
    await wait();
    findCourse(courseId);
    return db.lectures.filter((l) => l.course_id === Number(courseId)).map(lectureView);
  },

  async uploadLecture(courseId, file) {
    await wait(700);
    findCourse(courseId);
    if (!file.name.toLowerCase().endsWith(".pdf")) {
      throw new ApiError(415, "UNSUPPORTED_FILE_TYPE", "Upload a PDF file.");
    }
    const lecture = {
      id: db.nextId++,
      course_id: Number(courseId),
      title: file.name.replace(/\.pdf$/i, ""),
      original_filename: file.name,
      created_at: now(),
    };
    db.lectures.push(lecture);
    return lectureView(lecture);
  },

  async generateStudy(lectureId) {
    findLecture(lectureId);
    if (!db.materials[lectureId]) {
      await wait(1500); // pretend the AI is working
      saveMaterials(db, lectureId);
    }
    return studyView(lectureId);
  },

  async getStudy(lectureId) {
    await wait();
    findLecture(lectureId);
    if (!db.materials[lectureId]) {
      throw new ApiError(404, "STUDY_MATERIALS_NOT_FOUND", "Study materials not found.");
    }
    return studyView(lectureId);
  },

  async setFlashcardState(flashcardId, state) {
    await wait(100);
    const card = Object.values(db.materials)
      .flatMap((m) => m.flashcards)
      .find((c) => c.id === Number(flashcardId));
    if (!card) throw new ApiError(404, "FLASHCARD_NOT_FOUND", "Flashcard not found.");
    card.state = state;
    return { flashcard_id: card.id, state, updated_at: now() };
  },

  async submitAttempt(lectureId, answers) {
    await wait();
    findLecture(lectureId);
    const questions = db.materials[lectureId]?.quiz_questions || [];
    if (answers.length !== questions.length) {
      throw new ApiError(422, "INVALID_QUIZ_ANSWERS", "Answer every question exactly once.");
    }
    const results = questions.map((q) => {
      const answer = answers.find((a) => a.question_id === q.id);
      if (!answer) throw new ApiError(422, "INVALID_QUIZ_ANSWERS", "Missing answer.");
      return {
        question_id: q.id,
        selected_option_index: answer.selected_option_index,
        correct_option_index: q.correct_option_index,
        is_correct: answer.selected_option_index === q.correct_option_index,
        explanation: q.explanation,
      };
    });
    const score = results.filter((r) => r.is_correct).length;
    return {
      attempt_id: ++db.attempts,
      score,
      total_questions: questions.length,
      percentage: Math.round((score / questions.length) * 10000) / 100,
      results,
    };
  },

  async health() {
    return { status: "healthy", database: "healthy" };
  },
};
