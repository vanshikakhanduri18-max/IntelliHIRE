import type { SessionStatus } from "../../api/types";

interface StatusDisplay {
  label: string;
  action: string;
}

export const SESSION_STATUS_DISPLAY: Record<SessionStatus, StatusDisplay> = {
  CREATED: { label: "Not started", action: "Continue" },
  IN_PROGRESS: { label: "In progress", action: "Continue" },
  COMPLETED: { label: "Completed", action: "View" },
  EXPIRED: { label: "Time is up", action: "View" },
};
