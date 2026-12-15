// Captures the screenshots in docs/screenshots for the README and the demo.
// Run with: npm run screenshots   (mock mode, no backend needed)

import { test } from "@playwright/test";
import { login, SAMPLE_PDF } from "./helpers";

const DIR = "../docs/screenshots";

test("capture screenshots", async ({ page }) => {
  test.setTimeout(60_000);
  await page.setViewportSize({ width: 1280, height: 800 });

  await page.goto("/login");
  await page.screenshot({ path: `${DIR}/01-login.png` });

  await page.goto("/register");
  await page.getByRole("button", { name: "Create account" }).click();
  await page.screenshot({ path: `${DIR}/02-register-validation.png` });

  await login(page);
  await page.screenshot({ path: `${DIR}/03-courses.png` });

  await page.getByRole("button", { name: "+ New course" }).click();
  await page.getByLabel("Course name").fill("Operating Systems");
  await page.screenshot({ path: `${DIR}/04-new-course-dialog.png` });
  await page.getByRole("dialog").getByRole("button", { name: "Create course" }).click();

  await page.getByRole("link", { name: /Database Systems/ }).click();
  await page.getByLabel("Lecture PDF").setInputFiles(SAMPLE_PDF);
  await page.getByRole("button", { name: "Upload PDF" }).click();
  await page.getByText(/was uploaded/).waitFor();
  await page.screenshot({ path: `${DIR}/05-course-lectures.png` });

  await page.getByRole("link", { name: /sample-lecture/ }).click();
  await page.screenshot({ path: `${DIR}/06-generate.png` });
  await page.getByRole("button", { name: "Generate with AI" }).click();
  await page.getByRole("heading", { name: "Lecture summary" }).waitFor();
  await page.screenshot({ path: `${DIR}/07-summary.png` });

  await page.getByRole("tab", { name: /Flashcards/ }).click();
  await page.getByRole("button", { name: "✓ I know this" }).click();
  await page.getByText("1 of 5 known").waitFor();
  await page.getByRole("button", { name: "Show answer" }).click();
  await page.waitForTimeout(700); // let the flip animation finish
  await page.screenshot({ path: `${DIR}/08-flashcard-answer.png` });

  await page.getByRole("tab", { name: /Quiz/ }).click();
  await page.getByText("Primary key", { exact: true }).click();
  await page.getByText("First normal form", { exact: true }).click();
  await page.screenshot({ path: `${DIR}/09-quiz.png` });
  await page.getByText("All operations in a transaction succeed or none do").click();
  await page.getByText("SQL", { exact: true }).click();
  await page.getByRole("button", { name: "Submit quiz" }).click();
  await page.getByRole("heading", { name: /You scored/ }).waitFor();
  await page.waitForTimeout(600);
  await page.screenshot({ path: `${DIR}/10-quiz-results.png`, fullPage: true });

  // Mobile layout
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/courses"); // reload clears the in-memory session
  await login(page);
  await page.getByRole("link", { name: /Database Systems/ }).waitFor();
  await page.screenshot({ path: `${DIR}/11-mobile-courses.png` });

  await page.getByRole("link", { name: /Database Systems/ }).click();
  await page.getByRole("link", { name: /Introduction to Databases/ }).click();
  await page.getByRole("tab", { name: /Flashcards/ }).click();
  await page.mouse.move(0, 0);
  await page.waitForTimeout(400);
  await page.screenshot({ path: `${DIR}/12-mobile-flashcards.png` });
});
