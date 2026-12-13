/** Helpers for tests that drive the whole app against a fake API. */

import { render } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { vi } from "vitest";

import { App } from "../App";
import { saveSession, type User } from "../auth/session";
import { fakeToken } from "./tokens";

type Reply = { status: number; body?: unknown } | Promise<{ status: number; body?: unknown }>;
/** A fixed reply, or one worked out each time the route is called. */
type Route = Reply | (() => Reply);

/**
 * Answers requests by "METHOD /path", ignoring any query string. The event list
 * is empty and there are two categories unless a test says otherwise; other
 * unlisted requests fail.
 */
export function fakeApi(routes: Record<string, Route> = {}) {
  const all: Record<string, Route> = {
    "GET /api/events": { status: 200, body: [] },
    "GET /api/events/categories": { status: 200, body: ["comedy", "concert"] },
    ...routes,
  };
  const fetchMock = vi.fn(async (url: string, init: RequestInit) => {
    const route = all[`${init.method} ${url.split("?")[0]}`];
    if (!route) throw new Error(`Unexpected request: ${init.method} ${url}`);
    const { status, body } = await (typeof route === "function" ? route() : route);
    return new Response(status === 204 ? null : JSON.stringify(body), { status });
  });
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

export function userNamed(role: User["role"] = "user"): User {
  return { id: 1, email: "asha@example.com", role };
}

export function signedIn(role: User["role"] = "user") {
  saveSession({ token: fakeToken(), user: userNamed(role) });
}

export function renderApp(path = "/") {
  const user = userEvent.setup();
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
  return user;
}
