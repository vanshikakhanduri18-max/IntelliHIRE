import type { BusinessErrorBody, ValidationErrorBody } from "./types";

export const GENERIC_ERROR_MESSAGE = "Something went wrong. Please try again.";

export const ErrorCode = {
  EMAIL_ALREADY_REGISTERED: "EMAIL_ALREADY_REGISTERED",
  INVALID_TOKEN: "INVALID_TOKEN",
  PROFILE_NOT_FOUND: "PROFILE_NOT_FOUND",
  SESSION_NOT_FOUND: "SESSION_NOT_FOUND",
  SESSION_ALREADY_STARTED: "SESSION_ALREADY_STARTED",
  SESSION_NOT_IN_PROGRESS: "SESSION_NOT_IN_PROGRESS",
  QUESTION_NOT_CURRENT: "QUESTION_NOT_CURRENT",
} as const;

export type ErrorCode = (typeof ErrorCode)[keyof typeof ErrorCode];

export class ApiError extends Error {
  readonly status: number;
  readonly code: string | null;
  readonly fieldErrors: Record<string, string>;

  constructor(status: number, code: string | null, message: string, fieldErrors: Record<string, string> = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.fieldErrors = fieldErrors;
  }

  hasCode(...codes: ErrorCode[]): boolean {
    return codes.some((code) => code === this.code);
  }
}

export function toApiError(status: number, body: unknown): ApiError {
  if (isBusinessErrorBody(body)) {
    return new ApiError(status, body.code, body.detail);
  }
  if (isValidationErrorBody(body) && body.detail.length > 0) {
    const fieldErrors = Object.fromEntries(body.detail.map((error) => [String(error.loc.at(-1)), error.msg]));
    return new ApiError(status, null, body.detail[0].msg, fieldErrors);
  }
  return new ApiError(status, null, GENERIC_ERROR_MESSAGE);
}

export function asApiError(error: unknown): ApiError {
  return error instanceof ApiError ? error : new ApiError(0, null, GENERIC_ERROR_MESSAGE);
}

function isBusinessErrorBody(body: unknown): body is BusinessErrorBody {
  return isObject(body) && typeof body.code === "string" && typeof body.detail === "string";
}

function isValidationErrorBody(body: unknown): body is ValidationErrorBody {
  return isObject(body) && Array.isArray(body.detail);
}

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}
