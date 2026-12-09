import type { InterviewSessionData } from "../../api/types";

export interface SessionViewProps {
  session: InterviewSessionData;
  onSessionChange: (session: InterviewSessionData) => void;
  onSessionStale: () => void;
}
