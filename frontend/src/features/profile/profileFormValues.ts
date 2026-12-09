import type { CandidateProfileData, CandidateProfileForm } from "../../api/types";

export type ProfileFormValues = Record<Exclude<keyof CandidateProfileData, "user_id" | "updated_at">, string>;

export function toProfileFormValues(profile: CandidateProfileData | null): ProfileFormValues {
  return {
    phone: profile?.phone ?? "",
    college: profile?.college ?? "",
    graduation_year: profile?.graduation_year?.toString() ?? "",
    experience_years: profile?.experience_years.toString() ?? "",
    target_role: profile?.target_role ?? "",
    skills: profile?.skills ?? "",
    resume_url: profile?.resume_url ?? "",
  };
}

export function toCandidateProfileForm(values: ProfileFormValues): CandidateProfileForm {
  const form: CandidateProfileForm = {
    phone: values.phone,
    college: values.college,
    graduation_year: values.graduation_year === "" ? null : Number(values.graduation_year),
    target_role: values.target_role,
    skills: values.skills,
    resume_url: values.resume_url,
  };
  if (values.experience_years !== "") {
    form.experience_years = Number(values.experience_years);
  }
  return form;
}
