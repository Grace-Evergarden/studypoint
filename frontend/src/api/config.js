// Central place for frontend configuration read from Vite env variables.

export const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1"
).replace(/\/$/, "");

// Mock mode lets the UI run without a backend (`npm run dev:mock`).
export const USE_MOCKS =
  import.meta.env.MODE === "mock" || import.meta.env.VITE_USE_MOCKS === "true";

// Must match the backend limit in docs/DECISIONS.md (DEC-009): 10 MB.
export const MAX_PDF_SIZE_BYTES = 10 * 1024 * 1024;
