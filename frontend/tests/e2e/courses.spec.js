import { expect, test } from "@playwright/test";
import { login } from "./helpers";

test.beforeEach(async ({ page }) => login(page));

test("lists, creates, renames and deletes a course", async ({ page }) => {
  await expect(page.getByRole("link", { name: /Database Systems/ })).toBeVisible();

  // Create (with empty-name validation first)
  await page.getByRole("button", { name: "+ New course" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Create course" }).click();
  await expect(page.getByText("Course name cannot be empty.")).toBeVisible();
  await page.getByLabel("Course name").fill("Operating Systems");
  await page.getByRole("dialog").getByRole("button", { name: "Create course" }).click();
  await expect(page.getByRole("link", { name: /Operating Systems/ })).toBeVisible();

  // Rename
  await page.getByRole("button", { name: "Rename Operating Systems" }).click();
  await page.getByLabel("Course name").fill("Operating Systems II");
  await page.getByRole("dialog").getByRole("button", { name: "Save" }).click();
  await expect(page.getByRole("link", { name: /Operating Systems II/ })).toBeVisible();

  // Delete
  await page.getByRole("button", { name: "Delete Operating Systems II" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Delete course" }).click();
  await expect(page.getByRole("link", { name: /Operating Systems II/ })).toHaveCount(0);
});
