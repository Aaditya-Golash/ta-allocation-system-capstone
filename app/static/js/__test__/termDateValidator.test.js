import { describe, it, expect } from "vitest";
import { validateTermDates } from "../termDatesValidator";

describe("validateTermDates", () => {
  it("validates correct input", () => {
    const error = validateTermDates({
      year: "2025/26",
      session: "Winter",
      term: "T1",
      termStart: new Date("2025-09-01"),
      termEnd: new Date("2025-12-01"),
      appStart: new Date("2025-06-01"),
      appEnd: new Date("2025-08-01"),
    });

    expect(error).toBe("");
  });

  it("throws error for invalid year format", () => {
    const error = validateTermDates({
      year: "2025-26",
      session: "Winter",
      term: "T1",
      termStart: new Date(),
      termEnd: new Date(),
      appStart: new Date(),
      appEnd: new Date(),
    });
    expect(error).toContain("Year format must be YYYY/YY");
  });

  it("throws error if application end is after term start", () => {
    const error = validateTermDates({
      year: "2025/26",
      session: "Winter",
      term: "T1",
      termStart: new Date("2025-09-01"),
      termEnd: new Date("2025-12-01"),
      appStart: new Date("2025-06-01"),
      appEnd: new Date("2025-10-01"),
    });
    expect(error).toContain("Application end dates must be before");
  });
});
