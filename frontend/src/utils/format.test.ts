import { describe, expect, it } from "vitest";
import { formatCountdown, formatDateTime, formatEnumLabel } from "./format";

describe("formatEnumLabel", () => {
  it.each([
    ["SYSTEM_DESIGN", "System Design"],
    ["EASY", "Easy"],
    ["HR", "HR"],
    ["IN_PROGRESS", "In Progress"],
  ])("shows %s as %s", (value, label) => {
    expect(formatEnumLabel(value)).toBe(label);
  });
});

describe("formatCountdown", () => {
  it.each([
    [640, "10:40"],
    [5, "0:05"],
    [3600, "60:00"],
    [0, "0:00"],
  ])("shows %i seconds as %s", (seconds, text) => {
    expect(formatCountdown(seconds)).toBe(text);
  });
});

describe("formatDateTime", () => {
  it("shows a dash for a missing date", () => {
    expect(formatDateTime(null)).toBe("—");
  });
});
