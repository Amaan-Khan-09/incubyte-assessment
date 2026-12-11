import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { fakeApi, renderApp, signedIn, userNamed } from "../test/app";
import { fakeToken } from "../test/tokens";

async function submit(user: ReturnType<typeof renderApp>, email: string, password: string) {
  if (email) await user.type(screen.getByLabelText("Email"), email);
  if (password) await user.type(screen.getByLabelText("Password"), password);
  await user.click(screen.getByRole("button", { name: "Create account" }));
}

describe("registration", () => {
  it("creates the account, logs in and opens the home page", async () => {
    const fetchMock = fakeApi({
      "POST /api/auth/register": { status: 201, body: userNamed() },
      "POST /api/auth/login": { status: 200, body: { access_token: fakeToken(), user: userNamed() } },
    });
    const user = renderApp("/register");

    await submit(user, "asha@example.com", "correct horse");

    expect(await screen.findByRole("heading", { name: "Upcoming events" })).toBeInTheDocument();
    expect(fetchMock.mock.calls.map(([url]) => url)).toEqual(["/api/auth/register", "/api/auth/login", "/api/events"]);
  });

  it("says when the email is already taken", async () => {
    fakeApi({
      "POST /api/auth/register": { status: 409, body: { detail: "An account with this email already exists." } },
    });
    const user = renderApp("/register");

    await submit(user, "asha@example.com", "correct horse");

    expect(await screen.findByRole("alert")).toHaveTextContent("An account with this email already exists.");
  });

  it.each([
    ["no email", "", "correct horse", "Enter your email address."],
    ["a 7 character password", "asha@example.com", "short12", "Password must be 8 to 128 characters."],
  ])("rejects %s without calling the server", async (_, email, password, message) => {
    const fetchMock = fakeApi({});
    const user = renderApp("/register");

    await submit(user, email, password);

    expect(screen.getByRole("alert")).toHaveTextContent(message);
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("states the password rule up front", () => {
    renderApp("/register");

    expect(screen.getByLabelText("Password")).toHaveAccessibleDescription("8 to 128 characters.");
  });

  it("links back to login", async () => {
    const user = renderApp("/register");

    await user.click(screen.getByRole("link", { name: "Log in" }));

    expect(screen.getByRole("heading", { name: "Log in" })).toBeInTheDocument();
  });

  it("is skipped by someone already logged in", () => {
    signedIn();

    renderApp("/register");

    expect(screen.getByRole("heading", { name: "Upcoming events" })).toBeInTheDocument();
  });
});
