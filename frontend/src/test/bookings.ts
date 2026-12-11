import type { Booking } from "../bookings/types";

export function aBooking(overrides: Partial<Booking> = {}): Booking {
  return {
    id: 7,
    tickets: 2,
    total_price: 999,
    booked_at: "2030-05-01T08:00:00Z",
    status: "confirmed",
    event: {
      id: 1,
      code: "ROCK1",
      name: "Rock Night",
      venue: "Town Hall",
      category: "concert",
      starts_at: "2030-06-01T14:00:00Z",
    },
    ...overrides,
  };
}
