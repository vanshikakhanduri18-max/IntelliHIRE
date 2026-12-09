import { type FormEvent, useState } from "react";
import { useNavigate } from "react-router";
import { interviewApi } from "../../api/interviewApi";
import type { SetupOptionsData } from "../../api/types";
import { paths } from "../../app/paths";
import { Alert } from "../../components/feedback/Alert";
import { Button } from "../../components/ui/Button";
import { SelectField } from "../../components/ui/SelectField";
import { useApiAction } from "../../hooks/useApiAction";
import { formatEnumLabel, formatMinutes } from "../../utils/format";
import {
  findCompany,
  findDuration,
  initialSelection,
  questionCountChoices,
  selectCompany,
  selectDuration,
  toInterviewSessionForm,
} from "./setupSelection";

export function InterviewSetupForm({ options }: { options: SetupOptionsData }) {
  const navigate = useNavigate();
  const [selection, setSelection] = useState(() => initialSelection(options));
  const action = useApiAction();
  const fieldErrors = action.error?.fieldErrors ?? {};
  const roles = findCompany(options, selection.companyId)?.roles ?? [];
  const questionCounts = questionCountChoices(findDuration(options, selection.durationMinutes));

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const session = await action.run(() => interviewApi.createSession(toInterviewSessionForm(selection)));
    if (session) {
      navigate(paths.interview(session.id));
    }
  }

  return (
    <form className="stack" onSubmit={handleSubmit} noValidate>
      <Alert message={action.error?.message} />
      <div className="form-grid">
        <SelectField
          label="Company"
          value={selection.companyId}
          onChange={(event) => setSelection(selectCompany(options, selection, event.target.value))}
          options={options.companies.map((company) => ({ value: String(company.id), label: company.name }))}
          error={fieldErrors.company_id}
        />
        <SelectField
          label="Role"
          value={selection.roleId}
          onChange={(event) => setSelection({ ...selection, roleId: event.target.value })}
          options={roles.map((role) => ({ value: String(role.id), label: role.title }))}
          error={fieldErrors.role_id}
        />
        <SelectField
          label="Round"
          value={selection.round}
          onChange={(event) => setSelection({ ...selection, round: event.target.value })}
          options={options.rounds.map((round) => ({ value: round, label: formatEnumLabel(round) }))}
          error={fieldErrors.round}
        />
        <SelectField
          label="Difficulty"
          value={selection.difficulty}
          onChange={(event) => setSelection({ ...selection, difficulty: event.target.value })}
          options={options.difficulties.map((difficulty) => ({ value: difficulty, label: formatEnumLabel(difficulty) }))}
          error={fieldErrors.difficulty}
        />
        <SelectField
          label="Duration"
          value={selection.durationMinutes}
          onChange={(event) => setSelection(selectDuration(options, selection, event.target.value))}
          options={options.durations.map((duration) => ({
            value: String(duration.minutes),
            label: formatMinutes(duration.minutes),
          }))}
          error={fieldErrors.duration_minutes}
        />
        <SelectField
          label="Number of questions"
          value={selection.maxQuestions}
          onChange={(event) => setSelection({ ...selection, maxQuestions: event.target.value })}
          options={questionCounts.map((count) => ({ value: String(count), label: String(count) }))}
          error={fieldErrors.max_questions}
        />
      </div>
      <Button type="submit" disabled={action.isRunning}>
        Create interview
      </Button>
    </form>
  );
}
