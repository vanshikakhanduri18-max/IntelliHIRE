import { ApiError, ErrorCode, GENERIC_ERROR_MESSAGE, toApiError } from "./apiError";
import { tokenStorage } from "./tokenStorage";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

type HttpMethod = "GET" | "POST" | "PUT";

interface RequestOptions {
  method?: HttpMethod;
  body?: unknown;
  query?: Record<string, string | number>;
}

export async function apiRequest<T>(path: string, { method = "GET", body, query }: RequestOptions = {}): Promise<T> {
  const response = await send(buildUrl(path, query), method, body);
  const json: unknown = await response.json().catch(() => null);
  if (response.ok) {
    return json as T;
  }
  const error = toApiError(response.status, json);
  if (error.hasCode(ErrorCode.INVALID_TOKEN)) {
    tokenStorage.clear();
  }
  throw error;
}

function buildUrl(path: string, query: RequestOptions["query"]): string {
  if (!query) {
    return `${API_BASE_URL}${path}`;
  }
  const params = new URLSearchParams(Object.entries(query).map(([name, value]) => [name, String(value)]));
  return `${API_BASE_URL}${path}?${params}`;
}

async function send(url: string, method: HttpMethod, body: unknown): Promise<Response> {
  const headers: Record<string, string> = {};
  const token = tokenStorage.read();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  if (body !== undefined) {
    headers["Content-Type"] = "application/json";
  }
  try {
    return await fetch(url, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) });
  } catch {
    throw new ApiError(0, null, GENERIC_ERROR_MESSAGE);
  }
}
