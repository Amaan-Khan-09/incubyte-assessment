import { screen, waitFor, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { fakeApi, renderApp, signedIn } from "../test/app";
import { anEvent } from "../test/events";

type User = ReturnType<typeof renderApp>;

/** Open the home page as an admin, with a list that routes can change. */
async function asAdmin(routes: Parameters<typeof fakeApi>[0] = {}, list = [anEvent()]) {
  signedIn("admin");
  const events = [...list];
  const fetchMock = fakeApi({
    "GET /api/events": () => ({ status: 200, body: [...events] }),
    ...routes,
  });
  const user = renderApp("/");
  await screen.findByRole("heading", { name: "Upcoming events" });
  if (list.length) await screen.findByRole("article", { name: list[0].name });
  else await screen.findByText("No upcoming events yet.");
  return { user, events, fetchMock };
}

function requests(fetchMock: ReturnType<typeof fakeApi>, method: string) {
  return fetchMock.mock.calls
    .filter(([, init]) => init.method === method)
    .map(([url, init]) => ({ url, body: init.body ? JSON.parse(init.body as string) : undefined }));
}

const form = (name: string) => within(screen.getByRole("form", { name }));
const card = (name: string) => within(screen.getByRole("article", { name }));
const click = (user: User, name: string) => user.click(screen.getByRole("button", { name }));

async function fill(user: User, values: Record<string, string>) {
  const dialog = form("Add event");
  for (const [label, value] of Object.entries(values)) {
    if (value) await user.type(dialog.getByLabelText(label), value);
  }
}

const jazz = {
  Code: "jazz1",
  Name: "Jazz Evening",
  Venue: "Blue Club",
  Category: "theatre",
  "Date and time": "2030-06-01T19:30",
  "Price (₹)": "250",
  Seats: "40",
};

describe("administration", () => {
  it("is hidden from ordinary users", async () => {
    signedIn("user");
    fakeApi({ "GET /api/events": { status: 200, body: [anEvent()] } });
    renderApp("/");

    await screen.findByRole("article", { name: "Rock Night" });

    for (const name of ["Add event", "Edit", "Add seats", "Delete"]) {
      expect(screen.queryByRole("button", { name })).not.toBeInTheDocument();
    }
  });

  it("adds an event and refreshes the list", async () => {
    const created = anEvent({ id: 2, name: "Jazz Evening" });
    const { user, events, fetchMock } = await asAdmin({
      "POST /api/events": () => {
        events.push(created);
        return { status: 201, body: created };
      },
    });

    await click(user, "Add event");
    await fill(user, jazz);
    await click(user, "Save event");

    expect(await screen.findByRole("article", { name: "Jazz Evening" })).toBeInTheDocument();
    expect(screen.queryByRole("form", { name: "Add event" })).not.toBeInTheDocument();
    expect(requests(fetchMock, "POST")).toEqual([
      {
        url: "/api/events",
        body: {
          code: "jazz1",
          name: "Jazz Evening",
          venue: "Blue Club",
          category: "theatre",
          // 19:30 in India is 14:00 UTC.
          starts_at: "2030-06-01T14:00:00.000Z",
          price: "250",
          seats_available: 40,
        },
      },
    ]);
  });

  it("lets an admin name a new category, suggesting the ones in use", async () => {
    const { user, fetchMock } = await asAdmin({ "POST /api/events": { status: 201, body: anEvent({ id: 2 }) } });
    await click(user, "Add event");

    const input = form("Add event").getByLabelText("Category") as HTMLInputElement;
    await screen.findByRole("option", { name: "Comedy" });
    const suggested = Array.from(input.list!.options, (option) => option.value);
    expect(suggested).toEqual(expect.arrayContaining(["comedy", "concert", "theatre", "workshop"]));
    expect(new Set(suggested).size).toBe(suggested.length);

    await fill(user, { ...jazz, Category: "Poetry Slam" });
    await click(user, "Save event");

    expect(requests(fetchMock, "POST")[0].body.category).toBe("Poetry Slam");
  });

  it.each([
    ["a missing category", { ...jazz, Category: "" }, "Fill in every field."],
    ["a missing name", { ...jazz, Name: "" }, "Fill in every field."],
    ["a price with three decimals", { ...jazz, "Price (₹)": "9.999" }, "Price must be a number with up to two decimals."],
    ["half a seat", { ...jazz, Seats: "2.5" }, "Seats must be a whole number."],
  ])("does not send %s", async (_, values, message) => {
    const { user, fetchMock } = await asAdmin();

    await click(user, "Add event");
    await fill(user, Object.fromEntries(Object.entries(values).filter(([, value]) => value)));
    await click(user, "Save event");

    expect(form("Add event").getByRole("alert")).toHaveTextContent(message);
    expect(requests(fetchMock, "POST")).toEqual([]);
  });

  it("keeps the form and explains when the server refuses", async () => {
    const detail = "An event with this code already exists.";
    const { user } = await asAdmin({ "POST /api/events": { status: 409, body: { detail } } });

    await click(user, "Add event");
    await fill(user, jazz);
    await click(user, "Save event");

    expect(await form("Add event").findByRole("alert")).toHaveTextContent(detail);
    expect(form("Add event").getByLabelText("Code")).toHaveValue("jazz1");
  });

  it("can abandon the form", async () => {
    const { user } = await asAdmin();

    await click(user, "Add event");
    await click(user, "Cancel");

    expect(screen.queryByRole("form", { name: "Add event" })).not.toBeInTheDocument();
  });

  it("edits an event without touching its seats or exact start time", async () => {
    const original = anEvent({ starts_at: "2030-06-01T14:00:45Z" });
    const { user, fetchMock } = await asAdmin({ "PUT /api/events/1": { status: 200, body: original } }, [original]);

    await click(user, "Edit");
    const dialog = form("Edit event");
    expect(dialog.getByLabelText("Date and time")).toHaveValue("2030-06-01T19:30");
    expect(dialog.queryByLabelText("Seats")).not.toBeInTheDocument();
    await user.clear(dialog.getByLabelText("Name"));
    await user.type(dialog.getByLabelText("Name"), "Rock Night II");
    await click(user, "Save event");

    await screen.findByRole("article", { name: "Rock Night" });
    expect(requests(fetchMock, "PUT")).toEqual([
      {
        url: "/api/events/1",
        body: {
          code: "ROCK1",
          name: "Rock Night II",
          venue: "Town Hall",
          category: "concert",
          starts_at: "2030-06-01T14:00:45Z",
          price: "499.5",
        },
      },
    ]);
  });

  it("asks before deleting", async () => {
    const { user, events, fetchMock } = await asAdmin({
      "DELETE /api/events/1": () => {
        events.length = 0;
        return { status: 204 };
      },
    });

    await click(user, "Delete");
    expect(card("Rock Night").getByText("Delete this event?")).toBeInTheDocument();
    await click(user, "Keep it");
    expect(requests(fetchMock, "DELETE")).toEqual([]);

    await click(user, "Delete");
    await click(user, "Yes, delete");

    expect(await screen.findByText("No upcoming events yet.")).toBeInTheDocument();
    expect(requests(fetchMock, "DELETE")).toHaveLength(1);
  });

  it("shows why a deletion was refused", async () => {
    const detail = "This event has confirmed bookings.";
    const { user } = await asAdmin({ "DELETE /api/events/1": { status: 409, body: { detail } } });

    await click(user, "Delete");
    await click(user, "Yes, delete");

    expect(await card("Rock Night").findByRole("alert")).toHaveTextContent(detail);
  });

  it("offers only deletion for an event that has started", async () => {
    await asAdmin({}, [anEvent({ starts_at: "2020-01-01T10:00:00Z" })]);

    expect(screen.getByRole("button", { name: "Delete" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Edit" })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Add seats" })).not.toBeInTheDocument();
  });

  it("withdraws editing when the event starts while the page is open", async () => {
    await asAdmin({}, [anEvent({ starts_at: new Date(Date.now() + 1500).toISOString() })]);
    const edit = screen.getByRole("button", { name: "Edit" });

    await waitFor(() => expect(edit).not.toBeInTheDocument(), { timeout: 3000 });
    expect(screen.getByRole("button", { name: "Delete" })).toBeInTheDocument();
  });

  it("adds seats and shows the new total", async () => {
    const { user, events, fetchMock } = await asAdmin({
      "POST /api/events/1/add-seats": () => {
        events[0] = anEvent({ seats_available: 150 });
        return { status: 200, body: events[0] };
      },
    });

    await click(user, "Add seats");
    await user.type(screen.getByLabelText("Seats to add"), "50");
    await click(user, "Add");

    expect(await screen.findByText("150 seats left")).toBeInTheDocument();
    expect(screen.queryByLabelText("Seats to add")).not.toBeInTheDocument();
    expect(requests(fetchMock, "POST")).toEqual([{ url: "/api/events/1/add-seats", body: { seats: 50 } }]);
  });

  it.each(["0", "2.5", "-3"])("does not send %s as a number of seats to add", async (value) => {
    const { user, fetchMock } = await asAdmin();

    await click(user, "Add seats");
    await user.type(screen.getByLabelText("Seats to add"), value);
    await click(user, "Add");

    expect(card("Rock Night").getByRole("alert")).toHaveTextContent("Enter a whole number of at least 1.");
    expect(requests(fetchMock, "POST")).toEqual([]);
  });
});
