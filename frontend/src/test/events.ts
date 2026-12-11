import type { EventItem } from "../events/types";

export function anEvent(overrides: Partial<EventItem> = {}): EventItem {
  return {
    id: 1,
    code: "ROCK1",
    name: "Rock Night",
    venue: "Town Hall",
    category: "concert",
    starts_at: "2030-06-01T14:00:00Z",
    price: 499.5,
    seats_available: 100,
    ...overrides,
  };
}
