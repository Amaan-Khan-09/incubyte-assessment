export const CATEGORIES = ["concert", "conference", "sports", "theatre", "other"] as const;

export type Category = (typeof CATEGORIES)[number];

/** An event as the API describes it. */
export interface EventItem {
  id: number;
  code: string;
  name: string;
  venue: string;
  category: Category;
  /** ISO 8601, in UTC. */
  starts_at: string;
  /** Rupees. */
  price: number;
  seats_available: number;
}
