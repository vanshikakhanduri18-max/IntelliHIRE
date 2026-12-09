import { apiRequest } from "./client";
import type {
  AnswerForm,
  CurrentQuestionData,
  InterviewSessionData,
  InterviewSessionForm,
  SetupOptionsData,
} from "./types";

const INTERVIEWS_PATH = "/api/interviews";

function sessionPath(sessionId: number): string {
  return `${INTERVIEWS_PATH}/${sessionId}`;
}

export const interviewApi = {
  getSetupOptions: () => apiRequest<SetupOptionsData>(`${INTERVIEWS_PATH}/setup-options`),
  createSession: (form: InterviewSessionForm) =>
    apiRequest<InterviewSessionData>(INTERVIEWS_PATH, { method: "POST", body: form }),
  listSessions: (pageNumber: number, pageSize: number) =>
    apiRequest<InterviewSessionData[]>(INTERVIEWS_PATH, { query: { page_number: pageNumber, page_size: pageSize } }),
  getSession: (sessionId: number) => apiRequest<InterviewSessionData>(sessionPath(sessionId)),
  startSession: (sessionId: number) =>
    apiRequest<InterviewSessionData>(`${sessionPath(sessionId)}/start`, { method: "POST" }),
  getCurrentQuestion: (sessionId: number) =>
    apiRequest<CurrentQuestionData>(`${sessionPath(sessionId)}/current-question`),
  submitAnswer: (sessionId: number, form: AnswerForm) =>
    apiRequest<InterviewSessionData>(`${sessionPath(sessionId)}/answers`, { method: "POST", body: form }),
  endSession: (sessionId: number) => apiRequest<InterviewSessionData>(`${sessionPath(sessionId)}/end`, { method: "POST" }),
};
