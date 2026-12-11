import { screen, waitFor, within } from "@testing-library/react";
import { beforeEach, expect, test } from "vitest";

import type { EventItem } from "../events/types";
import { aBooking } from "../test/bookings";
import { fakeApi, renderApp, signedIn } from "../test/app";
import { anEvent } from "../test/events";

const BOOK = "POST /api/events/1/book";

beforeEach(() => signedIn());

function listing(event: Partial<EventItem> = {}) {
  return { status: 200, body: [anEvent(event)] };
}

async function card() {
  return within(await screen.findByRole("article", { name: "Rock Night" }));
}

async function enterTickets(user: ReturnType<typeof renderApp>, value: string) {
  const input = (await card()).getByLabelText("Tickets");
  await user.clear(input);
  if (value) await user.type(input, value);
}

function bookingRequests(fetchMock: ReturnType<typeof fakeApi>) {
  return fetchMock.mock.calls.filter(([, init]) => init.method === "POST").map(([, init]) => JSON.parse(String(init.body)));
}

test("books the chosen number of tickets and shows the new seat count", async () => {
  let seats = 100;
  const fetchMock = fakeApi({
    "GET /api/events": () => listing({ seats_available: seats }),
    [BOOK]: () => {
      seats = 98;
      return { status: 201, body: aBooking() };
    },
  });
  const user = renderApp();

  await enterTickets(user, "2");
  await user.click((await card()).getByRole("button", { name: "Book" }));

  expect(await (await card()).findByRole("status")).toHaveTextContent("Booked 2 tickets for ₹999.");
  expect(await (await card()).findByText("98 seats left")).toBeInTheDocument();
  expect(bookingRequests(fetchMock)).toEqual([{ tickets: 2 }]);
});

test("books one ticket unless told otherwise", async () => {
  const fetchMock = fakeApi({
    "GET /api/events": listing(),
    [BOOK]: { status: 201, body: aBooking({ tickets: 1, total_price: 499.5 }) },
  });
  const user = renderApp();

  await user.click((await card()).getByRole("button", { name: "Book" }));

  expect(await (await card()).findByRole("status")).toHaveTextContent("Booked 1 ticket for ₹499.50.");
  expect(bookingRequests(fetchMock)).toEqual([{ tickets: 1 }]);
});

test.each(["", "0", "-1", "1.5", "two"])("does not send %j as a ticket count", async (value) => {
  const fetchMock = fakeApi({ "GET /api/events": listing() });
  const user = renderApp();

  await enterTickets(user, value);
  await user.click((await card()).getByRole("button", { name: "Book" }));

  expect((await card()).getByRole("alert")).toHaveTextContent("Enter a whole number of at least 1.");
  expect(bookingRequests(fetchMock)).toEqual([]);
});

test("shows why the server refused and refreshes the seat count", async () => {
  let seats = 100;
  fakeApi({
    "GET /api/events": () => listing({ seats_available: seats }),
    [BOOK]: () => {
      seats = 1;
      return { status: 409, body: { detail: "Only 1 seat is left." } };
    },
  });
  const user = renderApp();

  await enterTickets(user, "5");
  await user.click((await card()).getByRole("button", { name: "Book" }));

  expect(await (await card()).findByRole("alert")).toHaveTextContent("Only 1 seat is left.");
  expect(await (await card()).findByText("1 seat left")).toBeInTheDocument();
});

test("cannot be pressed again while a booking is being sent", async () => {
  fakeApi({ "GET /api/events": listing(), [BOOK]: new Promise(() => {}) });
  const user = renderApp();
  const button = (await card()).getByRole("button", { name: "Book" });

  await user.click(button);

  expect(button).toBeDisabled();
});

test("is disabled when the event is sold out", async () => {
  fakeApi({ "GET /api/events": listing({ seats_available: 0 }) });
  renderApp();

  expect((await card()).getByRole("button", { name: "Book" })).toBeDisabled();
  expect((await card()).queryByLabelText("Tickets")).not.toBeInTheDocument();
});

test("is disabled when the event has started", async () => {
  fakeApi({ "GET /api/events": listing({ starts_at: "2020-01-01T10:00:00Z" }) });
  renderApp();

  expect((await card()).getByRole("button", { name: "Book" })).toBeDisabled();
  expect((await card()).getByText("This event has started.")).toBeInTheDocument();
});

test("becomes disabled when the event starts while the page is open", async () => {
  fakeApi({ "GET /api/events": listing({ starts_at: new Date(Date.now() + 1500).toISOString() }) });
  renderApp();
  const button = (await card()).getByRole("button", { name: "Book" });
  expect(button).toBeEnabled();

  await waitFor(() => expect(button).toBeDisabled(), { timeout: 3000 });
});
