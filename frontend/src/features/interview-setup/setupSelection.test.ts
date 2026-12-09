import { describe, expect, it } from "vitest";
import type { SetupOptionsData } from "../../api/types";
import { initialSelection, selectCompany, selectDuration, toInterviewSessionForm } from "./setupSelection";

const OPTIONS: SetupOptionsData = {
  companies: [
    { id: 1, name: "Amazon", roles: [{ id: 1, title: "SDE-1" }] },
    { id: 2, name: "Google", roles: [{ id: 5, title: "Software Engineer" }] },
  ],
  rounds: ["HR", "TECHNICAL"],
  difficulties: ["EASY", "HARD"],
  durations: [
    { minutes: 15, max_questions: 5 },
    { minutes: 60, max_questions: 20 },
  ],
};

describe("interview setup selection", () => {
  it("starts with the first option of every list and the most questions allowed", () => {
    expect(toInterviewSessionForm(initialSelection(OPTIONS))).toEqual({
      company_id: 1,
      role_id: 1,
      round: "HR",
      difficulty: "EASY",
      duration_minutes: 15,
      max_questions: 5,
    });
  });

  it("resets the role when the company changes", () => {
    expect(selectCompany(OPTIONS, initialSelection(OPTIONS), "2").roleId).toBe("5");
  });

  it("resets the number of questions when the duration changes", () => {
    expect(selectDuration(OPTIONS, initialSelection(OPTIONS), "60").maxQuestions).toBe("20");
  });
});
