import type { InterviewSessionData } from "../../api/types";
import { paths } from "../../app/paths";
import { ButtonLink } from "../../components/ui/Button";
import { DescriptionList } from "../../components/ui/DescriptionList";
import { formatDateTime } from "../../utils/format";
import { describeSessionSetup } from "../sessions/sessionDescriptions";
import { SESSION_STATUS_DISPLAY } from "../sessions/sessionStatus";

export function SummaryView({ session }: { session: InterviewSessionData }) {
  return (
    <section className="stack">
      <h1>{SESSION_STATUS_DISPLAY[session.status].label}</h1>
      <DescriptionList
        items={[
          ...describeSessionSetup(session),
          { term: "Answered", details: session.answered_count },
          { term: "Skipped", details: session.skipped_count },
          { term: "Total questions", details: session.total_questions },
          { term: "Started", details: formatDateTime(session.started_at) },
          { term: "Ended", details: formatDateTime(session.ended_at) },
        ]}
      />
      <div className="toolbar">
        <ButtonLink to={paths.dashboard}>Back to dashboard</ButtonLink>
      </div>
    </section>
  );
}
