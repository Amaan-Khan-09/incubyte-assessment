/** Turns the search form into the API's query string. */

export interface Filters {
  name: string;
  venue: string;
  category: string;
  /** Local calendar dates, as YYYY-MM-DD. */
  fromDate: string;
  toDate: string;
  minPrice: string;
  maxPrice: string;
}

export const NO_FILTERS: Filters = {
  name: "",
  venue: "",
  category: "",
  fromDate: "",
  toDate: "",
  minPrice: "",
  maxPrice: "",
};

/** The request that lists events matching the filters. */
export function eventsPath(filters: Filters): string {
  const query = new URLSearchParams();
  const add = (key: string, value: string) => value && query.set(key, value);

  add("name", filters.name.trim());
  add("venue", filters.venue.trim());
  add("category", filters.category);
  // A date covers the whole of that day where the user is.
  add("date_from", filters.fromDate && new Date(`${filters.fromDate}T00:00:00`).toISOString());
  add("date_to", filters.toDate && new Date(`${filters.toDate}T23:59:59.999`).toISOString());
  add("min_price", filters.minPrice);
  add("max_price", filters.maxPrice);

  return query.size ? `/api/events/search?${query}` : "/api/events";
}
