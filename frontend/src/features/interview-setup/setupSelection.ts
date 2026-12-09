import type {
  CompanyOptionData,
  Difficulty,
  DurationOptionData,
  InterviewRound,
  InterviewSessionForm,
  SetupOptionsData,
} from "../../api/types";

export interface SetupSelection {
  companyId: string;
  roleId: string;
  round: string;
  difficulty: string;
  durationMinutes: string;
  maxQuestions: string;
}

export function initialSelection(options: SetupOptionsData): SetupSelection {
  const company = options.companies.at(0);
  const duration = options.durations.at(0);
  return {
    companyId: company ? String(company.id) : "",
    roleId: firstRoleId(company),
    round: options.rounds.at(0) ?? "",
    difficulty: options.difficulties.at(0) ?? "",
    durationMinutes: duration ? String(duration.minutes) : "",
    maxQuestions: duration ? String(duration.max_questions) : "",
  };
}

export function selectCompany(options: SetupOptionsData, selection: SetupSelection, companyId: string): SetupSelection {
  return { ...selection, companyId, roleId: firstRoleId(findCompany(options, companyId)) };
}

export function selectDuration(options: SetupOptionsData, selection: SetupSelection, minutes: string): SetupSelection {
  const duration = findDuration(options, minutes);
  return { ...selection, durationMinutes: minutes, maxQuestions: duration ? String(duration.max_questions) : "" };
}

export function findCompany(options: SetupOptionsData, companyId: string): CompanyOptionData | undefined {
  return options.companies.find((company) => String(company.id) === companyId);
}

export function findDuration(options: SetupOptionsData, minutes: string): DurationOptionData | undefined {
  return options.durations.find((duration) => String(duration.minutes) === minutes);
}

export function questionCountChoices(duration: DurationOptionData | undefined): number[] {
  return duration ? Array.from({ length: duration.max_questions }, (_, index) => index + 1) : [];
}

export function toInterviewSessionForm(selection: SetupSelection): InterviewSessionForm {
  return {
    company_id: Number(selection.companyId),
    role_id: Number(selection.roleId),
    round: selection.round as InterviewRound,
    difficulty: selection.difficulty as Difficulty,
    duration_minutes: Number(selection.durationMinutes),
    max_questions: Number(selection.maxQuestions),
  };
}

function firstRoleId(company: CompanyOptionData | undefined): string {
  const role = company?.roles.at(0);
  return role ? String(role.id) : "";
}
