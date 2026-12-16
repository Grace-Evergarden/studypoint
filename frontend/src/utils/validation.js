// Client-side checks that mirror the backend limits in docs/API.md.
// They give instant feedback; the backend still validates everything.

import { MAX_PDF_SIZE_BYTES } from "../api/config";

export const MAX_COURSE_NAME = 120;
export const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function validateCourseName(name) {
  const trimmed = name.trim();
  if (!trimmed) return "Course name cannot be empty.";
  if (trimmed.length > MAX_COURSE_NAME) return `Course name must be at most ${MAX_COURSE_NAME} characters.`;
  return "";
}

export function validateRegistration({ email, password, confirm }) {
  const errors = {};
  if (!EMAIL_PATTERN.test(email.trim())) errors.email = "Enter a valid email address.";
  if (password.length < 8) errors.password = "Password must be at least 8 characters.";
  else if (password.length > 128) errors.password = "Password must be at most 128 characters.";
  if (confirm !== password) errors.confirm = "Passwords do not match.";
  return errors;
}

export function checkPdf(file) {
  if (!file) return "Choose a PDF file.";
  if (!file.name.toLowerCase().endsWith(".pdf")) return "Only PDF files can be uploaded.";
  if (file.size === 0) return "This file is empty.";
  if (file.size > MAX_PDF_SIZE_BYTES) return "This PDF is larger than the 10 MB limit.";
  return "";
}
