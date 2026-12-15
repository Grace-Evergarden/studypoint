import { expect, test } from "@playwright/test";
import { login, SAMPLE_PDF } from "./helpers";

test.beforeEach(async ({ page }) => login(page));

test("rejects a non-PDF file before uploading", async ({ page }) => {
  await page.getByRole("link", { name: /Database Systems/ }).click();
  await page.getByLabel("Lecture PDF").setInputFiles({ name: "notes.txt", mimeType: "text/plain", buffer: Buffer.from("hello") });
  await expect(page.getByRole("alert")).toHaveText("Only PDF files can be uploaded.");
  await expect(page.getByRole("button", { name: "Upload PDF" })).toBeDisabled();
});

test("full workflow: upload, generate, flashcards and quiz", async ({ page }) => {
  // Upload
  await page.getByRole("link", { name: /Software Engineering/ }).click();
  await expect(page.getByText("No lectures yet")).toBeVisible();
  await page.getByLabel("Lecture PDF").setInputFiles(SAMPLE_PDF);
  await page.getByRole("button", { name: "Upload PDF" }).click();
  await expect(page.getByText(/"sample-lecture" was uploaded/)).toBeVisible();

  // Generate
  await page.getByRole("link", { name: /sample-lecture/ }).click();
  await page.getByRole("button", { name: "Generate with AI" }).click();
  await expect(page.getByText(/Generating/)).toBeVisible();
  await expect(page.getByRole("heading", { name: "Lecture summary" })).toBeVisible({ timeout: 15_000 });
  await expect(page.getByText(/primary key/).first()).toBeVisible();

  // Flashcards: flip and mark known
  await page.getByRole("tab", { name: /Flashcards/ }).click();
  await expect(page.getByText("0 of 5 known")).toBeVisible();
  await page.getByRole("button", { name: "Show answer" }).click();
  await expect(page.getByTestId("card-answer")).toHaveText("It uniquely identifies each row in a table.");
  await page.getByRole("button", { name: "✓ I know this" }).click();
  await expect(page.getByText("1 of 5 known")).toBeVisible();
  await expect(page.getByText("Card 2 of 5")).toBeVisible();

  // "Still learning" filter hides known cards
  await page.getByRole("button", { name: "Still learning", exact: true }).click();
  await expect(page.getByText("Card 1 of 4")).toBeVisible();

  // Quiz: submit is disabled until every question is answered
  await page.getByRole("tab", { name: /Quiz/ }).click();
  const submit = page.getByRole("button", { name: "Submit quiz" });
  await expect(submit).toBeDisabled();
  await page.getByText("Primary key", { exact: true }).click();        // correct
  await page.getByText("First normal form", { exact: true }).click();  // wrong
  await page.getByText("All operations in a transaction succeed or none do").click(); // correct
  await page.getByText("SQL", { exact: true }).click();                // correct
  await expect(page.getByText("4 of 4 answered")).toBeVisible();
  await submit.click();

  // Results come from the server
  await expect(page.getByRole("heading", { name: "You scored 3 out of 4" })).toBeVisible();
  await expect(page.getByTestId("quiz-score")).toHaveText("75%");
  await expect(page.getByText("Incorrect")).toHaveCount(1);
  await expect(page.getByText(/Third normal form requires non-key columns/)).toBeVisible();

  await page.getByRole("button", { name: "Retake quiz" }).click();
  await expect(page.getByText("0 of 4 answered")).toBeVisible();
});

test("flashcard state persists after leaving the page", async ({ page }) => {
  await page.getByRole("link", { name: /Database Systems/ }).click();
  await page.getByRole("link", { name: /Introduction to Databases/ }).click();
  await page.getByRole("tab", { name: /Flashcards/ }).click();
  await page.getByRole("button", { name: "✓ I know this" }).click();
  await expect(page.getByText("1 of 5 known")).toBeVisible();

  await page.getByRole("link", { name: "Database Systems" }).click();
  await page.getByRole("link", { name: /Introduction to Databases/ }).click();
  await page.getByRole("tab", { name: /Flashcards/ }).click();
  await expect(page.getByText("1 of 5 known")).toBeVisible();
});

test("unknown routes show a 404 page", async ({ page }) => {
  await page.goto("/this/does/not/exist");
  await expect(page.getByText("Page not found")).toBeVisible();
});
