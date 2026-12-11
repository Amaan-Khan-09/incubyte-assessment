import { Link } from "react-router";

import { useResource } from "../api/useResource";
import type { Booking } from "../bookings/types";
import { BookingCard } from "../components/bookings/BookingCard";
import { LoadError } from "../components/LoadError";

export function MyBookingsPage() {
  const { data: bookings, error, reload } = useResource<Booking[]>("/api/bookings/me");

  return (
    <>
      <h1 className="font-display text-4xl uppercase sm:text-5xl">My bookings</h1>
      {error ? (
        <LoadError message={error} onRetry={reload} />
      ) : !bookings ? (
        <p className="mt-6 text-muted">Loading bookings…</p>
      ) : bookings.length === 0 ? (
        <div className="mt-6 rounded-2xl border border-dashed border-line bg-panel p-8">
          <p className="text-muted">You haven't booked anything yet.</p>
          <Link to="/" className="mt-3 inline-block font-semibold text-accent underline">
            Browse events
          </Link>
        </div>
      ) : (
        <div className="mt-6 grid items-start gap-5 lg:grid-cols-2">
          {bookings.map((booking) => (
            <BookingCard key={booking.id} booking={booking} onChanged={reload} />
          ))}
        </div>
      )}
    </>
  );
}
