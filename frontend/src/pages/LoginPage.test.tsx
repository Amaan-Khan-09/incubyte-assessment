import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { fakeApi, renderApp, signedIn, userNamed } from "../test/app";
import { fakeToken } from "../test/tokens";

const loginRoute = "POST /api/auth/login";

async function submitCredentials(user: ReturnType<typeof renderApp>, password = "correct horse") {
  await user.type(screen.getByLabelText("Email"), "asha@example.com");
  await user.type(screen.getByLabelText("Password"), password);
  await user.click(screen.getByRole("button", { name: "Log in" }));
}

describe("logging in", () => {
  it("sends a visitor to the login form", () => {
    renderApp("/");

    expect(screen.getByRole("heading", { name: "Log in" })).toBeInTheDocument();
  });

  it("sends the credentials and opens the home page", async () => {
    const fetchMock = fakeApi({
      [loginRoute]: { status: 200, body: { access_token: fakeToken(), user: userNamed() } },
    });
    const user = renderApp("/login");

    await submitCredentials(user);

    expect(await screen.findByRole("heading", { name: "Upcoming events" })).toBeInTheDocument();
    expect(screen.getByText("asha@example.com")).toBeInTheDocument();
    expect(JSON.parse(fetchMock.mock.calls[0][1].body as string)).toEqual({
      email: "asha@example.com",
      password: "correct horse",
    });
  });

  it("shows why a login failed and stays on the form", async () => {
    fakeApi({ [loginRoute]: { status: 401, body: { detail: "Incorrect email or password." } } });
    const user = renderApp("/login");

    await submitCredentials(user, "wrong password");

    expect(await screen.findByRole("alert")).toHaveTextContent("Incorrect email or password.");
    expect(screen.getByLabelText("Email")).toHaveValue("asha@example.com");
    expect(screen.getByRole("button", { name: "Log in" })).toBeEnabled();
  });

  it("blocks a second submission while the first is in progress", async () => {
    fakeApi({ [loginRoute]: new Promise<never>(() => {}) });
    const user = renderApp("/login");

    await submitCredentials(user);

    expect(screen.getByRole("button", { name: "Logging in…" })).toBeDisabled();
  });

  it("asks for missing details without calling the server", async () => {
    const fetchMock = fakeApi({});
    const user = renderApp("/login");

    await user.click(screen.getByRole("button", { name: "Log in" }));

    expect(screen.getByRole("alert")).toHaveTextContent("Enter your email address and password.");
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("links to registration", async () => {
    const user = renderApp("/login");

    await user.click(screen.getByRole("link", { name: "Create an account" }));

    expect(screen.getByRole("heading", { name: "Create account" })).toBeInTheDocument();
  });

  it.each(["/login", "/no-such-page"])("takes a logged-in user from %s to the home page", (path) => {
    signedIn();

    renderApp(path);

    expect(screen.getByRole("heading", { name: "Upcoming events" })).toBeInTheDocument();
  });
});
