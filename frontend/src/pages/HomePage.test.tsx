import { screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { fakeApi, renderApp, signedIn } from "../test/app";
import { anEvent } from "../test/events";

function showing(...events: ReturnType<typeof anEvent>[]) {
  signedIn();
  fakeApi({ "GET /api/events": { status: 200, body: events } });
  return renderApp("/");
}

function card(name: string) {
  return within(screen.getByRole("article", { name }));
}

describe("upcoming events", () => {
  it("shows each event's details in local time and rupees", async () => {
    showing(anEvent());

    expect(screen.getByText("Loading events…")).toBeInTheDocument();
    expect(await screen.findByRole("article", { name: "Rock Night" })).toBeInTheDocument();
    const details = card("Rock Night");
    expect(details.getByText("Concert")).toBeInTheDocument();
    expect(details.getByText("Town Hall")).toBeInTheDocument();
    // 14:00 UTC is 19:30 in the test time zone.
    expect(details.getByText(/Sat, 1 Jun,? 2030.*7:30\s*pm/i)).toBeInTheDocument();
    expect(details.getByText("₹499.50")).toBeInTheDocument();
    expect(details.getByText("100 seats left")).toBeInTheDocument();
    expect(screen.queryByText("Loading events…")).not.toBeInTheDocument();
  });

  it("labels free, nearly full and sold out events", async () => {
    showing(
      anEvent({ id: 1, name: "Open Day", price: 0, seats_available: 1 }),
      anEvent({ id: 2, name: "Full House", price: 1200, seats_available: 0 }),
    );

    await screen.findByRole("article", { name: "Open Day" });

    expect(card("Open Day").getByText("Free")).toBeInTheDocument();
    expect(card("Open Day").getByText("1 seat left")).toBeInTheDocument();
    expect(card("Full House").getByText("₹1,200")).toBeInTheDocument();
    expect(card("Full House").getByText("Sold out")).toBeInTheDocument();
  });

  it("says when nothing is planned", async () => {
    showing();

    expect(await screen.findByText("No upcoming events yet.")).toBeInTheDocument();
  });

  it("explains a failure and lets the user try again", async () => {
    signedIn();
    let attempts = 0;
    fakeApi({
      "GET /api/events": () =>
        ++attempts === 1 ? { status: 500, body: {} } : { status: 200, body: [anEvent()] },
    });
    const user = renderApp("/");

    expect(await screen.findByRole("alert")).toHaveTextContent("Something went wrong.");
    await user.click(screen.getByRole("button", { name: "Try again" }));

    expect(await screen.findByRole("article", { name: "Rock Night" })).toBeInTheDocument();
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });
});
