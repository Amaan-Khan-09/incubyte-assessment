/** How event values are written for people. Times are shown in local time. */

import type { Category } from "./types";

const wholeRupees = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 });
const rupeesAndPaise = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" });
const dateAndTime = new Intl.DateTimeFormat("en-IN", {
  weekday: "short",
  day: "numeric",
  month: "short",
  year: "numeric",
  hour: "numeric",
  minute: "2-digit",
});

export function formatPrice(rupees: number): string {
  if (rupees === 0) return "Free";
  return (Number.isInteger(rupees) ? wholeRupees : rupeesAndPaise).format(rupees);
}

export function formatWhen(iso: string): string {
  return dateAndTime.format(new Date(iso));
}

export function formatSeats(seats: number): string {
  if (seats === 0) return "Sold out";
  return seats === 1 ? "1 seat left" : `${seats.toLocaleString("en-IN")} seats left`;
}

export function formatTickets(tickets: number): string {
  return tickets === 1 ? "1 ticket" : `${tickets.toLocaleString("en-IN")} tickets`;
}

export function categoryLabel(category: Category): string {
  return category.charAt(0).toUpperCase() + category.slice(1);
}

/** The value a datetime-local input needs: local time without a zone. */
export function toLocalInput(iso: string): string {
  const date = new Date(iso);
  const two = (value: number) => String(value).padStart(2, "0");
  return `${date.getFullYear()}-${two(date.getMonth() + 1)}-${two(date.getDate())}T${two(date.getHours())}:${two(date.getMinutes())}`;
}
