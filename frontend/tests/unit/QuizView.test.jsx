import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import QuizView from "../../src/components/QuizView";

// Public questions never include answer keys (docs/API.md).
const questions = [
  { id: 1, question: "Which key is unique?", options: ["Foreign", "Primary", "None", "All"] },
  { id: 2, question: "Which is a language?", options: ["SQL", "CSV", "PDF", "PNG"] },
];

const serverResult = {
  attempt_id: 7,
  score: 1,
  total_questions: 2,
  percentage: 50.0,
  results: [
    { question_id: 1, selected_option_index: 1, correct_option_index: 1, is_correct: true, explanation: "Primary keys are unique." },
    { question_id: 2, selected_option_index: 1, correct_option_index: 0, is_correct: false, explanation: "SQL is a query language." },
  ],
};

describe("QuizView", () => {
  window.scrollTo = vi.fn();

  it("keeps submit disabled until every question is answered", async () => {
    render(<QuizView questions={questions} onSubmit={vi.fn()} />);
    const submit = screen.getByRole("button", { name: "Submit quiz" });
    expect(submit).toBeDisabled();
    await userEvent.click(screen.getByText("Primary"));
    expect(submit).toBeDisabled();
    await userEvent.click(screen.getByText("CSV"));
    expect(submit).toBeEnabled();
  });

  it("sends one answer per question and shows the server's score and explanations", async () => {
    const onSubmit = vi.fn().mockResolvedValue(serverResult);
    render(<QuizView questions={questions} onSubmit={onSubmit} />);

    expect(screen.queryByText(/Explanation/)).not.toBeInTheDocument();
    await userEvent.click(screen.getByText("Primary"));
    await userEvent.click(screen.getByText("CSV"));
    await userEvent.click(screen.getByRole("button", { name: "Submit quiz" }));

    expect(onSubmit).toHaveBeenCalledWith([
      { question_id: 1, selected_option_index: 1 },
      { question_id: 2, selected_option_index: 1 },
    ]);
    expect(await screen.findByText("You scored 1 out of 2")).toBeInTheDocument();
    expect(screen.getByTestId("quiz-score")).toHaveTextContent("50%");
    expect(screen.getByText("SQL is a query language.")).toBeInTheDocument();
    expect(screen.getByText("Your answer")).toBeInTheDocument();
  });

  it("shows an error if submission fails and lets the student retry", async () => {
    const { ApiError } = await import("../../src/api/errors");
    const onSubmit = vi.fn().mockRejectedValueOnce(new ApiError(422, "INVALID_QUIZ_ANSWERS", "bad"));
    render(<QuizView questions={questions} onSubmit={onSubmit} />);
    await userEvent.click(screen.getByText("Primary"));
    await userEvent.click(screen.getByText("SQL"));
    await userEvent.click(screen.getByRole("button", { name: "Submit quiz" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Please answer every question");
    expect(screen.getByRole("button", { name: "Submit quiz" })).toBeEnabled();
  });

  it("retake clears the previous answers", async () => {
    render(<QuizView questions={questions} onSubmit={vi.fn().mockResolvedValue(serverResult)} />);
    await userEvent.click(screen.getByText("Primary"));
    await userEvent.click(screen.getByText("CSV"));
    await userEvent.click(screen.getByRole("button", { name: "Submit quiz" }));
    await userEvent.click(await screen.findByRole("button", { name: "Retake quiz" }));
    expect(screen.getByText("0 of 2 answered")).toBeInTheDocument();
  });
});
