import { screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { fakeApi, renderApp, signedIn } from "../test/app";
import { anEvent } from "../test/events";

const everything = { status: 200, body: [anEvent()] };

async function openSearch(searchReply: Parameters<typeof fakeApi>[0] = {}) {
  signedIn();
  const fetchMock = fakeApi({ "GET /api/events": everything, ...searchReply });
  const user = renderApp("/");
  await screen.findByRole("article", { name: "Rock Night" });
  return { user, fetchMock };
}

/** Query parameters of the most recent search request. */
function lastQuery(fetchMock: ReturnType<typeof fakeApi>) {
  const urls = fetchMock.mock.calls.map(([url]) => url);
  const [path, query] = urls.at(-1)!.split("?");
  expect(path).toBe("/api/events/search");
  return Object.fromEntries(new URLSearchParams(query));
}

describe("searching and filtering", () => {
  it("sends every filled filter, with dates covering whole local days", async () => {
    const { user, fetchMock } = await openSearch({ "GET /api/events/search": { status: 200, body: [] } });

    await user.type(screen.getByLabelText("Name"), " rock ");
    await user.type(screen.getByLabelText("Venue"), "hall");
    await user.selectOptions(screen.getByLabelText("Category"), "concert");
    await user.type(screen.getByLabelText("From date"), "2030-06-01");
    await user.type(screen.getByLabelText("To date"), "2030-06-30");
    await user.type(screen.getByLabelText("Min price (₹)"), "100");
    await user.type(screen.getByLabelText("Max price (₹)"), "500.50");
    await user.click(screen.getByRole("button", { name: "Search" }));

    expect(await screen.findByText("No events match your search.")).toBeInTheDocument();
    expect(lastQuery(fetchMock)).toEqual({
      name: "rock",
      venue: "hall",
      category: "concert",
      // India is 5 hours 30 minutes ahead of UTC.
      date_from: "2030-05-31T18:30:00.000Z",
      date_to: "2030-06-30T18:29:59.999Z",
      min_price: "100",
      max_price: "500.50",
    });
  });

  it("offers the categories that events are in, including new ones", async () => {
    await openSearch({ "GET /api/events/categories": { status: 200, body: ["concert", "poetry slam"] } });

    await screen.findByRole("option", { name: "Poetry slam" });

    const options = within(screen.getByLabelText("Category")).getAllByRole("option");
    expect(options.map((option) => option.textContent)).toEqual(["All categories", "Concert", "Poetry slam"]);
  });

  it("leaves empty filters out", async () => {
    const { user, fetchMock } = await openSearch({ "GET /api/events/search": everything });

    await user.type(screen.getByLabelText("Venue"), "hall");
    await user.click(screen.getByRole("button", { name: "Search" }));
    await screen.findByRole("article", { name: "Rock Night" });

    expect(lastQuery(fetchMock)).toEqual({ venue: "hall" });
  });

  it("shows why a search was refused", async () => {
    const detail = "The minimum price is higher than the maximum price.";
    const { user } = await openSearch({ "GET /api/events/search": { status: 422, body: { detail } } });

    await user.type(screen.getByLabelText("Min price (₹)"), "9");
    await user.click(screen.getByRole("button", { name: "Search" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(detail);
  });

  it("returns to the full list when cleared", async () => {
    const { user } = await openSearch({ "GET /api/events/search": { status: 200, body: [] } });
    await user.type(screen.getByLabelText("Name"), "opera");
    await user.click(screen.getByRole("button", { name: "Search" }));
    await screen.findByText("No events match your search.");

    await user.click(screen.getByRole("button", { name: "Clear" }));

    expect(await screen.findByRole("article", { name: "Rock Night" })).toBeInTheDocument();
    expect(screen.getByLabelText("Name")).toHaveValue("");
  });

  it("does not let a slow earlier search overwrite a newer one", async () => {
    let finishSlowSearch!: (reply: { status: number; body: unknown }) => void;
    let searches = 0;
    const { user } = await openSearch({
      "GET /api/events/search": () =>
        ++searches === 1
          ? new Promise((resolve) => (finishSlowSearch = resolve))
          : { status: 200, body: [anEvent({ name: "Newer Result" })] },
    });

    await user.type(screen.getByLabelText("Name"), "a");
    await user.click(screen.getByRole("button", { name: "Search" }));
    await user.type(screen.getByLabelText("Name"), "b");
    await user.click(screen.getByRole("button", { name: "Search" }));
    await screen.findByRole("article", { name: "Newer Result" });
    finishSlowSearch({ status: 200, body: [anEvent({ name: "Older Result" })] });
    await new Promise((resolve) => setTimeout(resolve, 20));

    expect(screen.getByRole("article", { name: "Newer Result" })).toBeInTheDocument();
    expect(screen.queryByRole("article", { name: "Older Result" })).not.toBeInTheDocument();
  });
});
