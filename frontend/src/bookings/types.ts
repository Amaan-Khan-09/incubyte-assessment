import type { EventItem } from "../events/types";

/** A booking as the API describes it. */
export interface Booking {
  id: number;
  tickets: number;
  /** Rupees, fixed when the booking was made. */
  total_price: number;
  /** ISO 8601, in UTC. */
  booked_at: string;
  status: "confirmed" | "cancelled";
  event: Omit<EventItem, "price" | "seats_available">;
}
