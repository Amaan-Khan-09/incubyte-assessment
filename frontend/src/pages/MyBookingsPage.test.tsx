import { screen, waitFor, within } from "@testing-library/react";
import { beforeEach, expect, test } from "vitest";

import type { Booking } from "../bookings/types";
import { aBooking } from "../test/bookings";
import { fakeApi, renderApp, signedIn } from "../test/app";

const LIST = "GET /api/bookings/me";
const CANCEL = "POST /api/bookings/7/cancel";

beforeEach(() => signedIn());

function listing(...bookings: Booking[]) {
  return { status: 200, body: bookings };
}

function startingAt(starts_at: string): Booking {
  return aBooking({ event: { ...aBooking().event, starts_at } });
}

async function card(name = "Rock Night") {
  return within(await screen.findByRole("article", { name }));
}

test("is reached from the header and shows each booking", async () => {
  fakeApi({ [LIST]: listing(aBooking()) });
  const user = renderApp();

  await user.click(screen.getByRole("link", { name: "My bookings" }));

  expect(screen.getByRole("heading", { name: "My bookings" })).toBeInTheDocument();
  const booking = await card();
  expect(booking.getByText("Booking ID 7 · Event code ROCK1")).toBeInTheDocument();
  expect(booking.getByText("Town Hall")).toBeInTheDocument();
  expect(booking.getByText(/1 Jun,? 2030.*7:30/)).toBeInTheDocument();
  expect(booking.getByText("2 tickets")).toBeInTheDocument();
  expect(booking.getByText("₹999")).toBeInTheDocument();
  expect(booking.getByText("Confirmed")).toBeInTheDocument();
  expect(booking.getByText(/Booked on .*1 May,? 2030/)).toBeInTheDocument();
});

test("says so when nothing has been booked", async () => {
  fakeApi({ [LIST]: listing() });
  renderApp("/bookings");

  expect(await screen.findByText("You haven't booked anything yet.")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "Browse events" })).toHaveAttribute("href", "/");
});

test("offers another try when loading fails", async () => {
  let attempts = 0;
  fakeApi({
    [LIST]: () => (attempts++ ? listing(aBooking()) : { status: 500, body: { detail: "Database unavailable." } }),
  });
  const user = renderApp("/bookings");
  expect(await screen.findByRole("alert")).toHaveTextContent("Database unavailable.");

  await user.click(screen.getByRole("button", { name: "Try again" }));

  expect(await screen.findByRole("article", { name: "Rock Night" })).toBeInTheDocument();
});

test("cancels a booking after confirmation", async () => {
  let status: Booking["status"] = "confirmed";
  const fetchMock = fakeApi({
    [LIST]: () => listing(aBooking({ status })),
    [CANCEL]: () => {
      status = "cancelled";
      return { status: 200, body: aBooking({ status }) };
    },
  });
  const user = renderApp("/bookings");

  await user.click((await card()).getByRole("button", { name: "Cancel booking" }));
  await user.click((await card()).getByRole("button", { name: "Yes, cancel" }));

  expect(await (await card()).findByText("Cancelled")).toBeInTheDocument();
  expect((await card()).queryByRole("button")).not.toBeInTheDocument();
  expect(fetchMock.mock.calls.filter(([, init]) => init.method === "POST")).toHaveLength(1);
});

test("keeps the booking if the person changes their mind", async () => {
  const fetchMock = fakeApi({ [LIST]: listing(aBooking()) });
  const user = renderApp("/bookings");

  await user.click((await card()).getByRole("button", { name: "Cancel booking" }));
  await user.click((await card()).getByRole("button", { name: "Keep it" }));

  expect((await card()).getByRole("button", { name: "Cancel booking" })).toBeInTheDocument();
  expect(fetchMock.mock.calls.filter(([, init]) => init.method === "POST")).toHaveLength(0);
});

test("shows why a cancellation was refused", async () => {
  fakeApi({
    [LIST]: listing(aBooking()),
    [CANCEL]: { status: 409, body: { detail: "This booking is already cancelled." } },
  });
  const user = renderApp("/bookings");

  await user.click((await card()).getByRole("button", { name: "Cancel booking" }));
  await user.click((await card()).getByRole("button", { name: "Yes, cancel" }));

  expect(await (await card()).findByRole("alert")).toHaveTextContent("This booking is already cancelled.");
});

test.each([
  ["already cancelled", aBooking({ status: "cancelled" })],
  ["for an event that has started", startingAt("2020-01-01T10:00:00Z")],
])("offers no cancellation for a booking %s", async (_, booking) => {
  fakeApi({ [LIST]: listing(booking) });
  renderApp("/bookings");

  expect((await card()).queryByRole("button")).not.toBeInTheDocument();
});

test("withdraws cancellation when the event starts while the page is open", async () => {
  fakeApi({ [LIST]: listing(startingAt(new Date(Date.now() + 1500).toISOString())) });
  renderApp("/bookings");
  const button = (await card()).getByRole("button", { name: "Cancel booking" });

  await waitFor(() => expect(button).not.toBeInTheDocument(), { timeout: 3000 });
});
