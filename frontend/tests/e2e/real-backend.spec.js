// Integration test against the REAL FastAPI backend and PostgreSQL.
// Skipped unless E2E_REAL_BACKEND=true. See frontend/README.md for how to run it.
//
// Note: whether generation uses the real OpenAI adapter depends on how the backend
// is started. This test only proves the frontend <-> REST API integration.

import { expect, test } from "@playwright/test";
import { login, SAMPLE_PDF, uniqueEmail } from "./helpers";

test.skip(process.env.E2E_REAL_BACKEND !== "true", "Set E2E_REAL_BACKEND=true to run against a live backend");
test.describe.configure({ mode: "serial" });

const account = { email: uniqueEmail(), password: "integration-pass-123" };

test("register a new account through the API", async ({ page }) => {
  await page.goto("/register");
  await page.getByLabel("Email").fill(account.email);
  await page.getByLabel("Password", { exact: true }).fill(account.password);
  await page.getByLabel("Confirm password").fill(account.password);
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page.getByRole("heading", { name: "My courses" })).toBeVisible();
  await expect(page.getByText("No courses yet")).toBeVisible();
});

test("course CRUD is persisted by the backend", async ({ page }) => {
  await login(page, account);
  for (const name of ["Integration Course", "Temporary Course"]) {
    await page.getByRole("button", { name: "+ New course" }).click();
    await page.getByLabel("Course name").fill(name);
    await page.getByRole("dialog").getByRole("button", { name: "Create course" }).click();
    await expect(page.getByRole("link", { name: new RegExp(name) })).toBeVisible();
  }
  await page.getByRole("button", { name: "Rename Temporary Course" }).click();
  await page.getByLabel("Course name").fill("Renamed Course");
  await page.getByRole("dialog").getByRole("button", { name: "Save" }).click();
  await page.getByRole("button", { name: "Delete Renamed Course" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Delete course" }).click();

  // Reload = new session; data must come back from PostgreSQL.
  await page.reload();
  await login(page, account);
  await expect(page.getByRole("link", { name: /Integration Course/ })).toBeVisible();
  await expect(page.getByRole("link", { name: /Renamed Course/ })).toHaveCount(0);
});

test("server rejects a fake PDF and accepts a real one", async ({ page }) => {
  await login(page, account);
  await page.getByRole("link", { name: /Integration Course/ }).click();

  // Passes the browser check (.pdf name) but fails the server's signature check.
  await page.getByLabel("Lecture PDF").setInputFiles({ name: "fake.pdf", mimeType: "application/pdf", buffer: Buffer.from("not a pdf") });
  await page.getByRole("button", { name: "Upload PDF" }).click();
  await expect(page.getByRole("alert")).toHaveText("Please upload a PDF file.");

  await page.getByLabel("Lecture PDF").setInputFiles(SAMPLE_PDF);
  await page.getByRole("button", { name: "Upload PDF" }).click();
  await expect(page.getByText(/"sample-lecture" was uploaded/)).toBeVisible();
});

test("generate, study flashcards and submit a server-scored quiz", async ({ page }) => {
  await login(page, account);
  await page.getByRole("link", { name: /Integration Course/ }).click();
  await page.getByRole("link", { name: /sample-lecture/ }).click();
  await page.getByRole("button", { name: "Generate with AI" }).click();
  await expect(page.getByRole("heading", { name: "Lecture summary" })).toBeVisible({ timeout: 70_000 });

  await page.getByRole("tab", { name: /Flashcards/ }).click();
  await page.getByRole("button", { name: "✓ I know this" }).click();
  await expect(page.getByText(/^1 of \d+ known$/)).toBeVisible();

  await page.getByRole("tab", { name: /Quiz/ }).click();
  for (const fieldset of await page.locator("fieldset").all()) {
    await fieldset.locator("label").first().click();
  }
  await page.getByRole("button", { name: "Submit quiz" }).click();
  await expect(page.getByRole("heading", { name: /You scored \d+ out of \d+/ })).toBeVisible();
  await expect(page.getByText("Explanation:").first()).toBeVisible();
});

test("learning state survives a new session", async ({ page }) => {
  await login(page, account);
  await page.getByRole("link", { name: /Integration Course/ }).click();
  await expect(page.getByText("Ready to study")).toBeVisible();
  await page.getByRole("link", { name: /sample-lecture/ }).click();
  await page.getByRole("tab", { name: /Flashcards/ }).click();
  await expect(page.getByText(/^1 of \d+ known$/)).toBeVisible();
});

test("another student cannot open this course", async ({ page }) => {
  await login(page, account);
  await page.getByRole("link", { name: /Integration Course/ }).click();
  const courseUrl = page.url();

  const other = { email: uniqueEmail(), password: "other-student-123" };
  await page.getByRole("button", { name: "Log out" }).click();
  await page.goto("/register");
  await page.getByLabel("Email").fill(other.email);
  await page.getByLabel("Password", { exact: true }).fill(other.password);
  await page.getByLabel("Confirm password").fill(other.password);
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page.getByRole("heading", { name: "My courses" })).toBeVisible();

  // Navigate inside the app (no reload) so the session is kept.
  await page.evaluate((url) => { history.pushState({}, "", url); dispatchEvent(new PopStateEvent("popstate")); }, new URL(courseUrl).pathname);
  await expect(page.getByRole("alert")).toHaveText("This course could not be found.");
});
