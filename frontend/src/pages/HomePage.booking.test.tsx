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

type User = ReturnType<typeof renderApp>;

async function press(user: User, name: string) {
  await user.click((await card()).getByRole("button", { name }));
}

/** "Book" opens the confirmation window; this goes through with it. */
async function book(user: User) {
  await press(user, "Book");
  await press(user, "Confirm booking");
}

async function dialog(name: string) {
  return within(await (await card()).findByRole("dialog", { name }));
}

/** The value shown beside a label in the window. */
function detail(window: Awaited<ReturnType<typeof dialog>>, label: string) {
  return window.getByText(label).nextElementSibling?.textContent;
}

function bookingRequests(fetchMock: ReturnType<typeof fakeApi>) {
  return fetchMock.mock.calls.filter(([, init]) => init.method === "POST").map(([, init]) => JSON.parse(String(init.body)));
}

test("shows what is about to be booked before booking anything", async () => {
  const fetchMock = fakeApi({ "GET /api/events": listing() });
  const user = renderApp();

  await enterTickets(user, "2");
  await press(user, "Book");

  const window = await dialog("Confirm your booking");
  expect(detail(window, "Event")).toBe("Rock Night");
  expect(detail(window, "Event ID")).toBe("1");
  expect(detail(window, "Event code")).toBe("ROCK1");
  expect(detail(window, "Tickets")).toBe("2");
  expect(detail(window, "Price per ticket")).toBe("₹499.50");
  expect(detail(window, "Total amount")).toBe("₹999");
  expect(bookingRequests(fetchMock)).toEqual([]);
});

test.each(["the Back button", "the Escape key"])("closes without booking by %s", async (way) => {
  const fetchMock = fakeApi({ "GET /api/events": listing() });
  const user = renderApp();
  await press(user, "Book");

  if (way === "the Back button") await press(user, "Back");
  else await user.keyboard("{Escape}");

  expect((await card()).queryByRole("dialog")).not.toBeInTheDocument();
  expect(bookingRequests(fetchMock)).toEqual([]);
});

test("books after confirmation, gives the booking ID and shows the new seat count", async () => {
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
  await book(user);

  const window = await dialog("Booking confirmed");
  expect(detail(window, "Booking ID")).toBe("7");
  expect(detail(window, "Event ID")).toBe("1");
  expect(detail(window, "Total amount")).toBe("₹999");
  expect(await (await card()).findByText("98 seats left")).toBeInTheDocument();
  expect(bookingRequests(fetchMock)).toEqual([{ tickets: 2 }]);

  await press(user, "Done");

  expect((await card()).queryByRole("dialog")).not.toBeInTheDocument();
  expect((await card()).getByRole("status")).toHaveTextContent("Booked 2 tickets for ₹999.");
});

test("books one ticket unless told otherwise", async () => {
  const fetchMock = fakeApi({
    "GET /api/events": listing(),
    [BOOK]: { status: 201, body: aBooking({ tickets: 1, total_price: 499.5 }) },
  });
  const user = renderApp();

  await book(user);

  expect(await (await card()).findByRole("status")).toHaveTextContent("Booked 1 ticket for ₹499.50.");
  expect(bookingRequests(fetchMock)).toEqual([{ tickets: 1 }]);
});

test("does not offer to confirm more tickets than are left", async () => {
  const fetchMock = fakeApi({ "GET /api/events": listing({ seats_available: 3 }) });
  const user = renderApp();

  await enterTickets(user, "4");
  await press(user, "Book");

  expect((await card()).getByRole("alert")).toHaveTextContent("Only 3 seats are left.");
  expect((await card()).queryByRole("dialog")).not.toBeInTheDocument();
  expect(bookingRequests(fetchMock)).toEqual([]);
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
  await book(user);

  expect(await (await card()).findByRole("alert")).toHaveTextContent("Only 1 seat is left.");
  expect(await (await card()).findByText("1 seat left")).toBeInTheDocument();
});

test("cannot be pressed again while a booking is being sent", async () => {
  fakeApi({ "GET /api/events": listing(), [BOOK]: new Promise(() => {}) });
  const user = renderApp();
  await press(user, "Book");
  const confirm = (await card()).getByRole("button", { name: "Confirm booking" });

  await user.click(confirm);

  expect(confirm).toBeDisabled();
  expect((await card()).getByRole("button", { name: "Back" })).toBeDisabled();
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

test("cannot be confirmed once the event has started", async () => {
  fakeApi({ "GET /api/events": listing({ starts_at: new Date(Date.now() + 2500).toISOString() }) });
  const user = renderApp();
  await press(user, "Book");
  const confirm = (await card()).getByRole("button", { name: "Confirm booking" });

  await waitFor(() => expect(confirm).toBeDisabled(), { timeout: 4000 });
});
