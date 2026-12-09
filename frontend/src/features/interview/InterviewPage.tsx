import { useCallback } from "react";
import { useParams } from "react-router";
import { ErrorCode } from "../../api/apiError";
import { interviewApi } from "../../api/interviewApi";
import { AsyncContent } from "../../components/feedback/AsyncContent";
import { useApiData } from "../../hooks/useApiData";
import { NotFoundPage } from "../errors/NotFoundPage";
import { QuestionView } from "./QuestionView";
import { ReadyView } from "./ReadyView";
import type { SessionViewProps } from "./sessionViewProps";
import { SummaryView } from "./SummaryView";

export function InterviewPage() {
  const sessionId = Number(useParams().sessionId);
  if (!Number.isInteger(sessionId)) {
    return <NotFoundPage title="Interview not found" />;
  }
  return <InterviewSession key={sessionId} sessionId={sessionId} />;
}

function InterviewSession({ sessionId }: { sessionId: number }) {
  const loadSession = useCallback(() => interviewApi.getSession(sessionId), [sessionId]);
  const session = useApiData(loadSession);

  if (session.error?.hasCode(ErrorCode.SESSION_NOT_FOUND)) {
    return <NotFoundPage title="Interview not found" />;
  }
  return (
    <AsyncContent state={session}>
      {(current) => <SessionView session={current} onSessionChange={session.replace} onSessionStale={session.reload} />}
    </AsyncContent>
  );
}

function SessionView(props: SessionViewProps) {
  switch (props.session.status) {
    case "CREATED":
      return <ReadyView {...props} />;
    case "IN_PROGRESS":
      return <QuestionView {...props} />;
    default:
      return <SummaryView session={props.session} />;
  }
}
