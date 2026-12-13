/** Offered when adding an event. An administrator may type any other name. */
export const SUGGESTED_CATEGORIES = [
  "concert",
  "conference",
  "sports",
  "theatre",
  "workshop",
  "exhibition",
  "comedy",
  "festival",
];

/** An event as the API describes it. */
export interface EventItem {
  id: number;
  code: string;
  name: string;
  venue: string;
  category: string;
  /** ISO 8601, in UTC. */
  starts_at: string;
  /** Rupees. */
  price: number;
  seats_available: number;
}
