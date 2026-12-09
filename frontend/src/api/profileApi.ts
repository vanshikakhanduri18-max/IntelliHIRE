import { apiRequest } from "./client";
import type { CandidateProfileData, CandidateProfileForm } from "./types";

const MY_PROFILE_PATH = "/api/candidate-profiles/me";

export const profileApi = {
  getMine: () => apiRequest<CandidateProfileData>(MY_PROFILE_PATH),
  saveMine: (form: CandidateProfileForm) =>
    apiRequest<CandidateProfileData>(MY_PROFILE_PATH, { method: "PUT", body: form }),
};
