import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { describe, expect, it } from "vitest";

import { AppRoutes } from "../App";
import { fakeApi, renderApp, signedIn } from "../test/app";
import { AuthProvider, useAuth } from "./AuthContext";
import { loadSession } from "./session";

/** Stands in for the protected requests that event screens will make. */
function ProtectedRequest() {
  const { api } = useAuth();
  return <button onClick={() => void api("/api/events").catch(() => {})}>Load events</button>;
}

describe("session lifecycle", () => {
  it("keeps the user logged in after a reload", () => {
    signedIn();

    renderApp("/");

    expect(screen.getByText("asha@example.com")).toBeInTheDocument();
  });

  it("forgets the session on logout", async () => {
    signedIn();
    const user = renderApp("/");

    await user.click(screen.getByRole("button", { name: "Log out" }));

    expect(screen.getByRole("heading", { name: "Log in" })).toBeInTheDocument();
    expect(loadSession()).toBeNull();
    expect(screen.queryByRole("status")).not.toBeInTheDocument();
  });

  it("marks administrators", () => {
    signedIn("admin");

    renderApp("/");

    expect(screen.getByText("Admin")).toBeInTheDocument();
  });

  it("does not mark ordinary users", () => {
    signedIn("user");

    renderApp("/");

    expect(screen.queryByText("Admin")).not.toBeInTheDocument();
  });

  it("returns to login with an explanation when the server rejects the token", async () => {
    signedIn();
    fakeApi({ "GET /api/events": { status: 401, body: { detail: "Please log in." } } });
    const user = userEvent.setup();
    render(
      <MemoryRouter>
        <AuthProvider>
          <ProtectedRequest />
          <AppRoutes />
        </AuthProvider>
      </MemoryRouter>,
    );

    await user.click(screen.getByRole("button", { name: "Load events" }));

    expect(await screen.findByRole("status")).toHaveTextContent("Your session has expired.");
    expect(screen.getByRole("heading", { name: "Log in" })).toBeInTheDocument();
    expect(loadSession()).toBeNull();
  });
});
