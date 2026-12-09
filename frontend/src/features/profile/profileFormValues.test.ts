import { describe, expect, it } from "vitest";
import type { CandidateProfileData } from "../../api/types";
import { toCandidateProfileForm, toProfileFormValues } from "./profileFormValues";

const SAVED_PROFILE: CandidateProfileData = {
  user_id: 1,
  phone: "+91 98765 43210",
  college: "IIT Delhi",
  graduation_year: 2025,
  experience_years: 1,
  target_role: "SDE-1",
  skills: "Python, SQL",
  resume_url: null,
  updated_at: "2026-12-07T10:00:00Z",
};

describe("profile form values", () => {
  it("start empty when there is no profile", () => {
    expect(Object.values(toProfileFormValues(null)).every((value) => value === "")).toBe(true);
  });

  it("send a saved profile back unchanged, with blank text as an empty string", () => {
    expect(toCandidateProfileForm(toProfileFormValues(SAVED_PROFILE))).toEqual({
      phone: "+91 98765 43210",
      college: "IIT Delhi",
      graduation_year: 2025,
      experience_years: 1,
      target_role: "SDE-1",
      skills: "Python, SQL",
      resume_url: "",
    });
  });

  it("send an empty graduation year as null and leave out empty experience", () => {
    const form = toCandidateProfileForm(toProfileFormValues(null));

    expect(form.graduation_year).toBeNull();
    expect(form).not.toHaveProperty("experience_years");
  });
});
