import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError } from "../../src/api/errors";

vi.mock("../../src/api/client", () => ({
  api: {
    listCourses: vi.fn(),
    listLectures: vi.fn(),
    getStudy: vi.fn(),
    generateStudy: vi.fn(),
    setFlashcardState: vi.fn(),
    submitAttempt: vi.fn(),
  },
}));

const { api } = await import("../../src/api/client");
const { default: LecturePage } = await import("../../src/pages/LecturePage");

const study = {
  lecture_id: 5,
  summary: "Short summary of the lecture.",
  flashcards: [{ id: 1, question: "Q?", answer: "A", state: "learning" }],
  quiz_questions: [{ id: 1, question: "Pick one", options: ["a", "b", "c", "d"] }],
};

function renderPage() {
  return render(
    <MemoryRouter initialEntries={["/courses/1/lectures/5"]}>
      <Routes>
        <Route path="/courses/:courseId/lectures/:lectureId" element={<LecturePage />} />
      </Routes>
    </MemoryRouter>,
  );
}

function lecture(hasMaterials) {
  return [{ id: 5, course_id: 1, title: "Week 1", original_filename: "Week 1.pdf", has_study_materials: hasMaterials, created_at: "2026-12-11T12:00:00Z" }];
}

beforeEach(() => {
  vi.resetAllMocks();
  api.listCourses.mockResolvedValue([{ id: 1, name: "Databases", created_at: "2026-12-11T12:00:00Z" }]);
});

describe("LecturePage", () => {
  it("loads existing study materials and shows the summary", async () => {
    api.listLectures.mockResolvedValue(lecture(true));
    api.getStudy.mockResolvedValue(study);
    renderPage();
    expect(await screen.findByText("Short summary of the lecture.")).toBeInTheDocument();
    expect(screen.getByRole("tab", { name: /Flashcards/ })).toBeInTheDocument();
  });

  it("generates materials when none exist yet", async () => {
    api.listLectures.mockResolvedValue(lecture(false));
    api.generateStudy.mockResolvedValue(study);
    renderPage();
    await userEvent.click(await screen.findByRole("button", { name: "Generate with AI" }));
    expect(await screen.findByText("Short summary of the lecture.")).toBeInTheDocument();
    expect(api.generateStudy).toHaveBeenCalledWith("5");
  });

  it("shows a friendly error and a retry button if the AI is unavailable", async () => {
    api.listLectures.mockResolvedValue(lecture(false));
    api.generateStudy.mockRejectedValue(new ApiError(503, "AI_SERVICE_UNAVAILABLE", "x"));
    renderPage();
    await userEvent.click(await screen.findByRole("button", { name: "Generate with AI" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("The AI service is not available right now.");
    expect(screen.getByRole("button", { name: "Try again" })).toBeInTheDocument();
  });

  it("reverts a flashcard state change if saving fails", async () => {
    api.listLectures.mockResolvedValue(lecture(true));
    api.getStudy.mockResolvedValue(study);
    api.setFlashcardState.mockRejectedValue(new ApiError(404, "FLASHCARD_NOT_FOUND", "x"));
    renderPage();
    await userEvent.click(await screen.findByRole("tab", { name: /Flashcards/ }));
    await userEvent.click(screen.getByRole("button", { name: "✓ I know this" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("This flashcard could not be found.");
    expect(screen.getByText("0 of 1 known")).toBeInTheDocument();
  });

  it("shows an error for a lecture that does not exist", async () => {
    api.listLectures.mockResolvedValue([]);
    renderPage();
    expect(await screen.findByRole("alert")).toHaveTextContent("This lecture could not be found.");
  });
});
