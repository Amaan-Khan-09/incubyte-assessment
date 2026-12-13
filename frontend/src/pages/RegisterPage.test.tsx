import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { fakeApi, renderApp, signedIn, userNamed } from "../test/app";
import { fakeToken } from "../test/tokens";

async function submit(user: ReturnType<typeof renderApp>, email: string, password: string, confirmation = password) {
  if (email) await user.type(screen.getByLabelText("Email"), email);
  if (password) await user.type(screen.getByLabelText("Password"), password);
  if (confirmation) await user.type(screen.getByLabelText("Confirm password"), confirmation);
  await user.click(screen.getByRole("button", { name: "Create account" }));
}

describe("registration", () => {
  it("creates the account, then asks the person to log in", async () => {
    const fetchMock = fakeApi({ "POST /api/auth/register": { status: 201, body: userNamed() } });
    const user = renderApp("/register");

    await submit(user, "asha@example.com", "correct horse");

    expect(await screen.findByRole("heading", { name: "Log in" })).toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent("Account created. Please log in.");
    expect(screen.getByLabelText("Email")).toHaveValue("asha@example.com");
    expect(screen.getByLabelText("Password")).toHaveValue("");
    expect(fetchMock.mock.calls.map(([url]) => url)).toEqual(["/api/auth/register"]);
    expect(JSON.parse(fetchMock.mock.calls[0][1].body as string)).toEqual({
      email: "asha@example.com",
      password: "correct horse",
    });
  });

  it.each(["correct horsf", ""])("does not create an account when the confirmation is %j", async (confirmation) => {
    const fetchMock = fakeApi({});
    const user = renderApp("/register");

    await submit(user, "asha@example.com", "correct horse", confirmation);

    expect(screen.getByRole("alert")).toHaveTextContent("Passwords do not match.");
    expect(fetchMock).not.toHaveBeenCalled();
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
