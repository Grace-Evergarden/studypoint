import { describe, expect, it } from "vitest";
import { checkPdf, validateCourseName, validateRegistration } from "../../src/utils/validation";

const file = (name, size) => ({ name, size });

describe("checkPdf", () => {
  it("accepts a normal PDF", () => expect(checkPdf(file("lecture.PDF", 2000))).toBe(""));
  it("rejects missing, non-PDF, empty and oversized files", () => {
    expect(checkPdf(null)).toMatch(/Choose/);
    expect(checkPdf(file("notes.docx", 2000))).toMatch(/Only PDF/);
    expect(checkPdf(file("empty.pdf", 0))).toMatch(/empty/);
    expect(checkPdf(file("big.pdf", 10 * 1024 * 1024 + 1))).toMatch(/10 MB/);
  });
  it("accepts a file exactly at the 10 MB limit", () => {
    expect(checkPdf(file("max.pdf", 10 * 1024 * 1024))).toBe("");
  });
});

describe("validateCourseName", () => {
  it("requires a non-blank name of at most 120 characters", () => {
    expect(validateCourseName("   ")).toMatch(/empty/);
    expect(validateCourseName("a".repeat(121))).toMatch(/120/);
    expect(validateCourseName("  " + "a".repeat(120) + "  ")).toBe("");
  });
});

describe("validateRegistration", () => {
  it("returns no errors for valid input", () => {
    expect(validateRegistration({ email: "a@b.co", password: "12345678", confirm: "12345678" })).toEqual({});
  });
  it("reports each invalid field", () => {
    const errors = validateRegistration({ email: "nope", password: "short", confirm: "other" });
    expect(Object.keys(errors).sort()).toEqual(["confirm", "email", "password"]);
  });
  it("enforces the 128 character password maximum", () => {
    const long = "x".repeat(129);
    expect(validateRegistration({ email: "a@b.co", password: long, confirm: long }).password).toMatch(/128/);
  });
});
