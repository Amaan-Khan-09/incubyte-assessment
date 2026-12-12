import { Link } from "react-router";

import { useResource } from "../api/useResource";
import type { Booking } from "../bookings/types";
import { BookingCard } from "../components/bookings/BookingCard";
import { LoadError } from "../components/LoadError";

export function MyBookingsPage() {
  const { data: bookings, error, reload } = useResource<Booking[]>("/api/bookings/me");

  return (
    <>
      <div className="border-b border-paper/10 pb-9"><p className="eyebrow mb-3">Your collection</p><h1 className="font-display text-5xl tracking-[-.04em] sm:text-6xl">My bookings<span aria-hidden="true" className="text-accent">.</span></h1><p className="mt-3 text-sm text-muted sm:text-base">Every great plan starts with a place on the list.</p></div>
      {error ? (
        <LoadError message={error} onRetry={reload} />
      ) : !bookings ? (
        <p className="mt-6 text-muted">Loading bookings…</p>
      ) : bookings.length === 0 ? (
        <div className="glass-panel mt-8 rounded-[1.75rem] border border-line p-10 text-center">
          <p className="eyebrow mb-3">Your calendar is open</p>
          <p className="font-display text-3xl">You haven't booked anything yet.</p>
          <Link to="/" className="mt-3 inline-block font-semibold text-accent underline">
            Browse events
          </Link>
        </div>
      ) : (
        <div className="mt-8 grid items-start gap-6 lg:grid-cols-2">
          {bookings.map((booking) => (
            <BookingCard key={booking.id} booking={booking} onChanged={reload} />
          ))}
        </div>
      )}
    </>
  );
}
