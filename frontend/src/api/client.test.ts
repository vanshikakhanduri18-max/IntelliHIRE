import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError, GENERIC_ERROR_MESSAGE } from "./apiError";
import { apiRequest } from "./client";
import { tokenStorage } from "./tokenStorage";

function respondWith(status: number, body: unknown) {
  const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify(body), { status }));
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

async function requestError(): Promise<ApiError> {
  const error = await apiRequest("/api/anything").catch((caught: unknown) => caught);
  expect(error).toBeInstanceOf(ApiError);
  return error as ApiError;
}

beforeEach(() => {
  const store = new Map<string, string>();
  vi.stubGlobal("localStorage", {
    getItem: (key: string) => store.get(key) ?? null,
    setItem: (key: string, value: string) => store.set(key, value),
    removeItem: (key: string) => store.delete(key),
  });
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("apiRequest", () => {
  it("sends the token, the JSON body and the query string", async () => {
    tokenStorage.save("token-123");
    const fetchMock = respondWith(200, { id: 1 });

    const data = await apiRequest("/api/interviews", { method: "POST", body: { a: 1 }, query: { page_number: 2 } });

    expect(data).toEqual({ id: 1 });
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toMatch(/\/api\/interviews\?page_number=2$/);
    expect(init).toMatchObject({
      method: "POST",
      body: '{"a":1}',
      headers: { Authorization: "Bearer token-123", "Content-Type": "application/json" },
    });
  });

  it("turns a business error into its code and detail", async () => {
    respondWith(409, { code: "SESSION_NOT_IN_PROGRESS", detail: "Interview session 12 is EXPIRED" });

    const error = await requestError();

    expect([error.status, error.code, error.message]).toEqual([409, "SESSION_NOT_IN_PROGRESS", "Interview session 12 is EXPIRED"]);
  });

  it("turns a validation error into messages per field", async () => {
    respondWith(422, { detail: [{ loc: ["body", "password"], msg: "Too short", type: "string_too_short" }] });

    const error = await requestError();

    expect([error.message, error.fieldErrors]).toEqual(["Too short", { password: "Too short" }]);
  });

  it("deletes the token and tells listeners when the token is invalid", async () => {
    tokenStorage.save("expired");
    const listener = vi.fn();
    const unsubscribe = tokenStorage.onClear(listener);
    respondWith(401, { code: "INVALID_TOKEN", detail: "Log in again" });

    await requestError();

    expect(tokenStorage.read()).toBeNull();
    expect(listener).toHaveBeenCalledOnce();
    unsubscribe();
  });

  it("shows the generic message when the server cannot be reached", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));

    const error = await requestError();

    expect([error.status, error.message]).toEqual([0, GENERIC_ERROR_MESSAGE]);
  });
});
