import type { InterviewSessionData } from "../../api/types";
import { paths } from "../../app/paths";
import { ButtonLink } from "../../components/ui/Button";
import { formatDateTime, formatEnumLabel, formatMinutes } from "../../utils/format";
import { SESSION_STATUS_DISPLAY } from "./sessionStatus";

export function SessionList({ sessions }: { sessions: InterviewSessionData[] }) {
  if (sessions.length === 0) {
    return <p className="empty-state">No interviews yet.</p>;
  }
  return (
    <ul className="session-list">
      {sessions.map((session) => (
        <SessionRow key={session.id} session={session} />
      ))}
    </ul>
  );
}

function SessionRow({ session }: { session: InterviewSessionData }) {
  const status = SESSION_STATUS_DISPLAY[session.status];

  return (
    <li className="session-row">
      <div className="session-row__details">
        <p className="session-row__title">
          {session.company_name} · {session.role_title}
        </p>
        <p>
          {formatEnumLabel(session.round)} · {formatEnumLabel(session.difficulty)} ·{" "}
          {formatMinutes(session.duration_minutes)}
        </p>
        <p>
          <span className={`status status--${session.status.toLowerCase()}`}>{status.label}</span> ·{" "}
          {session.answered_count} of {session.total_questions} answered · {formatDateTime(session.created_at)}
        </p>
      </div>
      <ButtonLink to={paths.interview(session.id)} variant="secondary">
        {status.action}
      </ButtonLink>
    </li>
  );
}
