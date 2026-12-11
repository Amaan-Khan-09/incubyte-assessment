import { describe, expect, it, vi } from "vitest";

import { ApiError, createApiClient } from "./client";

function respond(status: number, body: unknown) {
  const text = typeof body === "string" ? body : JSON.stringify(body);
  const fetchMock = vi.fn(async () => new Response(text, { status }));
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

function client(token: string | null = null, onUnauthorized = vi.fn()) {
  return createApiClient({ getToken: () => token, onUnauthorized });
}

describe("API client", () => {
  it("sends JSON to the API and returns the parsed reply", async () => {
    const fetchMock = respond(200, { ok: true });

    const reply = await client()("/api/auth/login", { method: "POST", body: { email: "a@b.co" } });

    expect(reply).toEqual({ ok: true });
    expect(fetchMock).toHaveBeenCalledWith("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: '{"email":"a@b.co"}',
    });
  });

  it("adds the bearer token when logged in", async () => {
    const fetchMock = respond(200, []);

    await client("abc")("/api/events");

    expect(fetchMock).toHaveBeenCalledWith("/api/events", {
      method: "GET",
      headers: { Authorization: "Bearer abc" },
      body: undefined,
    });
  });

  it("prefixes a separately hosted API address", async () => {
    const fetchMock = respond(200, {});
    const request = createApiClient({
      baseUrl: "https://api.example.com",
      getToken: () => null,
      onUnauthorized: vi.fn(),
    });

    await request("/api/health");

    expect(fetchMock).toHaveBeenCalledWith("https://api.example.com/api/health", expect.anything());
  });

  it("reports the server's explanation of a failure", async () => {
    respond(409, { detail: "An account with this email already exists." });

    await expect(client()("/api/auth/register")).rejects.toEqual(
      new ApiError(409, "An account with this email already exists."),
    );
  });

  it("turns validation errors into readable text", async () => {
    respond(422, { detail: [{ loc: ["body", "email"], msg: "value is not a valid email address" }] });

    await expect(client()("/api/auth/register")).rejects.toMatchObject({
      status: 422,
      message: "email: value is not a valid email address",
    });
  });

  it("copes with a failure that is not JSON", async () => {
    respond(502, "<html>Bad gateway</html>");

    await expect(client()("/api/events")).rejects.toMatchObject({
      status: 502,
      message: "Something went wrong. Please try again.",
    });
  });

  it("explains that the server cannot be reached", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => Promise.reject(new TypeError("Failed to fetch"))));

    await expect(client()("/api/events")).rejects.toMatchObject({
      status: 0,
      message: "Can't reach the server. Check your connection and try again.",
    });
  });

  it("signals an expired session when a token is rejected", async () => {
    respond(401, { detail: "Please log in." });
    const onUnauthorized = vi.fn();

    await expect(client("old", onUnauthorized)("/api/events")).rejects.toBeInstanceOf(ApiError);

    expect(onUnauthorized).toHaveBeenCalledOnce();
  });

  it("does not treat a failed login as an expired session", async () => {
    respond(401, { detail: "Incorrect email or password." });
    const onUnauthorized = vi.fn();

    await expect(client(null, onUnauthorized)("/api/auth/login")).rejects.toBeInstanceOf(ApiError);

    expect(onUnauthorized).not.toHaveBeenCalled();
  });
});
