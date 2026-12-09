export const paths = {
  root: "/",
  login: "/login",
  signup: "/signup",
  dashboard: "/dashboard",
  profile: "/profile",
  history: "/interviews",
  newInterview: "/interviews/new",
  interviewPattern: "/interviews/:sessionId",
  interview: (sessionId: number) => `/interviews/${sessionId}`,
} as const;
