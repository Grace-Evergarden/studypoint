import { defineConfig, devices } from "@playwright/test";

// By default the e2e tests start the app in mock mode (no backend needed).
// To test against a running backend instead, start `npm run dev` yourself and set
// E2E_BASE_URL=http://localhost:5173 E2E_REAL_BACKEND=true (see frontend/README.md).
const baseURL = process.env.E2E_BASE_URL || "http://localhost:5174";

// Optional: use an already-installed Chrome instead of `npx playwright install`.
const launchOptions = process.env.PW_CHROMIUM_PATH ? { executablePath: process.env.PW_CHROMIUM_PATH } : {};

export default defineConfig({
  testDir: "tests/e2e",
  timeout: 30_000,
  fullyParallel: false,
  retries: 0,
  reporter: [["list"]],
  use: { baseURL, trace: "retain-on-failure", launchOptions },
  projects: [
    { name: "chromium", use: { ...devices["Desktop Chrome"] } },
    { name: "mobile", use: { ...devices["Pixel 7"] }, testIgnore: /screenshots|real-backend/ },
  ],
  webServer: process.env.E2E_BASE_URL
    ? undefined
    : { command: "npx vite --mode mock --port 5174 --strictPort", url: baseURL, reuseExistingServer: true },
});
