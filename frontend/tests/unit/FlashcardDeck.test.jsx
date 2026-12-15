import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import FlashcardDeck from "../../src/components/FlashcardDeck";

const cards = [
  { id: 11, question: "Q1?", answer: "A1", state: "learning" },
  { id: 12, question: "Q2?", answer: "A2", state: "known" },
  { id: 13, question: "Q3?", answer: "A3", state: "learning" },
];

describe("FlashcardDeck", () => {
  it("shows progress and flips the card", async () => {
    render(<FlashcardDeck cards={cards} onStateChange={vi.fn()} />);
    expect(screen.getByText("1 of 3 known")).toBeInTheDocument();
    expect(screen.getByText("Card 1 of 3")).toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Show answer" }));
    expect(screen.getByRole("button", { name: "Show question" })).toBeInTheDocument();
  });

  it("saves the state and moves to the next card", async () => {
    const onStateChange = vi.fn().mockResolvedValue();
    render(<FlashcardDeck cards={cards} onStateChange={onStateChange} />);

    await userEvent.click(screen.getByRole("button", { name: "✓ I know this" }));
    expect(onStateChange).toHaveBeenCalledWith(11, "known");
    expect(screen.getByText("Card 2 of 3")).toBeInTheDocument();
  });

  it("can show only the cards still being learned", async () => {
    render(<FlashcardDeck cards={cards} onStateChange={vi.fn()} />);
    await userEvent.click(screen.getByRole("button", { name: "Still learning", exact: true }));
    expect(screen.getByText("Card 1 of 2")).toBeInTheDocument();
    expect(screen.queryByText("Q2?")).not.toBeInTheDocument();
  });

  it("shows a message when saving fails", async () => {
    const onStateChange = vi.fn().mockRejectedValue(new Error("Could not save."));
    render(<FlashcardDeck cards={cards} onStateChange={onStateChange} />);
    await userEvent.click(screen.getByRole("button", { name: "🔁 Still learning" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Could not save.");
  });

  it("celebrates when every card is known in learning mode", async () => {
    const allKnown = cards.map((c) => ({ ...c, state: "known" }));
    render(<FlashcardDeck cards={allKnown} onStateChange={vi.fn()} />);
    await userEvent.click(screen.getByRole("button", { name: "Still learning", exact: true }));
    expect(screen.getByText(/You know every card/)).toBeInTheDocument();
  });
});
