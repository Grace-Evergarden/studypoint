import path from "node:path";
import { fileURLToPath } from "node:url";

export const SAMPLE_PDF = path.join(path.dirname(fileURLToPath(import.meta.url)), "fixtures", "sample-lecture.pdf");

// Demo account that exists in mock mode (src/api/fixtures.js).
export const DEMO = { email: "student@example.com", password: "password123" };

export async function login(page, { email, password } = DEMO) {
  await page.goto("/login");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByRole("heading", { name: "My courses" }).waitFor();
}

export function uniqueEmail() {
  return `student-${Date.now()}-${Math.floor(Math.random() * 1000)}@example.com`;
}
