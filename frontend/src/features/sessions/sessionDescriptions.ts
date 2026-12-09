import type { InterviewSessionData } from "../../api/types";
import type { Description } from "../../components/ui/DescriptionList";
import { formatEnumLabel, formatMinutes } from "../../utils/format";

export function describeSessionSetup(session: InterviewSessionData): Description[] {
  return [
    { term: "Company", details: session.company_name },
    { term: "Role", details: session.role_title },
    { term: "Round", details: formatEnumLabel(session.round) },
    { term: "Difficulty", details: formatEnumLabel(session.difficulty) },
    { term: "Duration", details: formatMinutes(session.duration_minutes) },
  ];
}
