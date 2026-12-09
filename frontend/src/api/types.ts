export type InterviewRound = "HR" | "TECHNICAL" | "CODING" | "SYSTEM_DESIGN" | "BEHAVIORAL";
export type Difficulty = "EASY" | "MEDIUM" | "HARD";
export type SessionStatus = "CREATED" | "IN_PROGRESS" | "COMPLETED" | "EXPIRED";

export interface RegisterForm {
  email: string;
  password: string;
  full_name: string;
}

export interface LoginForm {
  email: string;
  password: string;
}

export interface UserData {
  id: number;
  email: string;
  full_name: string;
  created_at: string;
}

export interface TokenData {
  access_token: string;
  token_type: "bearer";
}

interface CandidateProfileFields {
  phone: string | null;
  college: string | null;
  graduation_year: number | null;
  target_role: string | null;
  skills: string | null;
  resume_url: string | null;
}

export interface CandidateProfileForm extends CandidateProfileFields {
  experience_years?: number;
}

export interface CandidateProfileData extends CandidateProfileFields {
  experience_years: number;
  user_id: number;
  updated_at: string;
}

export interface RoleOptionData {
  id: number;
  title: string;
}

export interface CompanyOptionData {
  id: number;
  name: string;
  roles: RoleOptionData[];
}

export interface DurationOptionData {
  minutes: number;
  max_questions: number;
}

export interface SetupOptionsData {
  companies: CompanyOptionData[];
  rounds: InterviewRound[];
  difficulties: Difficulty[];
  durations: DurationOptionData[];
}

export interface InterviewSessionForm {
  company_id: number;
  role_id: number;
  round: InterviewRound;
  difficulty: Difficulty;
  duration_minutes: number;
  max_questions: number;
}

export interface InterviewSessionData {
  id: number;
  status: SessionStatus;
  company_id: number;
  company_name: string;
  role_id: number;
  role_title: string;
  round: InterviewRound;
  difficulty: Difficulty;
  duration_minutes: number;
  max_questions: number;
  total_questions: number;
  answered_count: number;
  skipped_count: number;
  remaining_seconds: number | null;
  created_at: string;
  started_at: string | null;
  expires_at: string | null;
  ended_at: string | null;
}

export interface CurrentQuestionData {
  session_id: number;
  question_id: number;
  position: number;
  total_questions: number;
  question_text: string;
  topic: string;
  difficulty: Difficulty;
  remaining_seconds: number | null;
}

export interface AnswerForm {
  question_id: number;
  answer_text: string | null;
}

export interface BusinessErrorBody {
  code: string;
  detail: string;
}

export interface ValidationErrorBody {
  detail: { loc: (string | number)[]; msg: string; type: string }[];
}
