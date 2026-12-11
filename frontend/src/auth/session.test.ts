import { describe, expect, it } from "vitest";

import { fakeToken } from "../test/tokens";
import { clearSession, loadSession, saveSession, type Session } from "./session";

const user = { id: 1, email: "asha@example.com", role: "user" as const };

describe("stored session", () => {
  it("is empty before anyone logs in", () => {
    expect(loadSession()).toBeNull();
  });

  it("survives a reload and can be cleared", () => {
    const session: Session = { token: fakeToken(), user };

    saveSession(session);
    expect(loadSession()).toEqual(session);

    clearSession();
    expect(loadSession()).toBeNull();
  });

  it("is discarded once the token has expired", () => {
    saveSession({ token: fakeToken(-1), user });

    expect(loadSession()).toBeNull();
    expect(localStorage.length).toBe(0);
  });

  it.each([
    ["unreadable JSON", "{not json"],
    ["the wrong shape", '{"token":5}'],
    ["a malformed token", JSON.stringify({ token: "nonsense", user })],
  ])("is discarded if it holds %s", (_, stored) => {
    localStorage.setItem("encore.session", stored);

    expect(loadSession()).toBeNull();
    expect(localStorage.length).toBe(0);
  });
});
