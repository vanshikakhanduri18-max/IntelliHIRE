import { interviewApi } from "../../api/interviewApi";
import { paths } from "../../app/paths";
import { useCurrentUser } from "../../auth/useAuth";
import { AsyncContent } from "../../components/feedback/AsyncContent";
import { ButtonLink } from "../../components/ui/Button";
import { useApiData } from "../../hooks/useApiData";
import { SessionList } from "../sessions/SessionList";

const LATEST_SESSIONS_COUNT = 5;

function loadLatestSessions() {
  return interviewApi.listSessions(1, LATEST_SESSIONS_COUNT);
}

export function DashboardPage() {
  const user = useCurrentUser();
  const sessions = useApiData(loadLatestSessions);

  return (
    <section className="stack">
      <header className="page-header">
        <h1>Welcome, {user.full_name}</h1>
        <p>{user.email}</p>
      </header>
      <div className="toolbar">
        <ButtonLink to={paths.newInterview}>New interview</ButtonLink>
        <ButtonLink to={paths.profile} variant="secondary">
          Profile
        </ButtonLink>
        <ButtonLink to={paths.history} variant="secondary">
          History
        </ButtonLink>
      </div>
      <h2>Latest interviews</h2>
      <AsyncContent state={sessions}>{(latest) => <SessionList sessions={latest} />}</AsyncContent>
    </section>
  );
}
