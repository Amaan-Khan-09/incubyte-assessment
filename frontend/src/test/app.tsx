/** Helpers for tests that drive the whole app against a fake API. */

import { render } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { vi } from "vitest";

import { App } from "../App";
import { saveSession, type User } from "../auth/session";
import { fakeToken } from "./tokens";

type Reply = { status: number; body: unknown } | Promise<never>;

/** Answers requests by "METHOD /path". Anything unlisted fails the test. */
export function fakeApi(routes: Record<string, Reply>) {
  const fetchMock = vi.fn(async (url: string, init: RequestInit) => {
    const route = routes[`${init.method} ${url}`];
    if (!route) throw new Error(`Unexpected request: ${init.method} ${url}`);
    const { status, body } = await route;
    return new Response(JSON.stringify(body), { status });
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
