/** One of the person's bookings, with cancellation while it is still possible. */

import { useId, useState } from "react";

import { useAction } from "../../api/useAction";
import { useAuth } from "../../auth/AuthContext";
import type { Booking } from "../../bookings/types";
import { formatPrice, formatTickets, formatWhen } from "../../events/format";
import { useHasStarted } from "../../events/useHasStarted";
import { Button } from "../Button";
import { ErrorNote } from "../ErrorNote";

interface BookingCardProps {
  booking: Booking;
  /** Called after the server answers, to refresh the list. */
  onChanged: () => void;
}

export function BookingCard({ booking, onChanged }: BookingCardProps) {
  const { api } = useAuth();
  const titleId = useId();
  const started = useHasStarted(booking.event.starts_at);
  const cancelled = booking.status === "cancelled";
  const [confirming, setConfirming] = useState(false);
  const { pending, error, run } = useAction();

  async function send() {
    try {
      await api(`/api/bookings/${booking.id}/cancel`, { method: "POST" });
    } finally {
      onChanged();
    }
  }

  return (
    <article aria-labelledby={titleId} className="glass-panel wrap-anywhere rounded-[1.75rem] border border-line p-6 sm:p-7">
      <div className="flex items-start justify-between gap-3">
        <h2 id={titleId} className="min-w-0 font-display text-3xl tracking-tight">
          {booking.event.name}
        </h2>
        <span
          className={`shrink-0 whitespace-nowrap rounded-full border px-3 py-1 text-xs font-bold uppercase ${cancelled ? "border-danger/60 text-danger" : "border-accent/60 text-accent"}`}
        >
          {cancelled ? "Cancelled" : "Confirmed"}
        </span>
      </div>
      <p className="mt-2 text-xs font-semibold text-accent">{`Booking ID ${booking.id} · Event code ${booking.event.code}`}</p>
      <p className="mt-3 text-sm font-semibold">{formatWhen(booking.event.starts_at)}</p>
      <p className="text-sm text-muted">{booking.event.venue}</p>
      <div className="mt-6 flex flex-wrap items-baseline justify-between gap-3 border-t border-dashed border-line pt-5">
        <p className="font-semibold">{formatTickets(booking.tickets)}</p>
        <p className="whitespace-nowrap font-display text-3xl">{formatPrice(booking.total_price)}</p>
      </div>
      <p className="mt-1 text-xs text-muted">Booked on {formatWhen(booking.booked_at)}</p>

      {!cancelled && !started && (
        <div className="mt-4">
          {confirming ? (
            <div className="flex flex-wrap items-center gap-2">
              <p className="mr-2 text-sm font-semibold">Cancel this booking?</p>
              <Button variant="danger" disabled={pending} onClick={() => void run(send, () => setConfirming(false))}>
                Yes, cancel
              </Button>
              <Button variant="secondary" onClick={() => setConfirming(false)}>
                Keep it
              </Button>
            </div>
          ) : (
            <Button variant="danger" onClick={() => setConfirming(true)}>
              Cancel booking
            </Button>
          )}
        </div>
      )}
      {error && (
        <div className="mt-3">
          <ErrorNote>{error}</ErrorNote>
        </div>
      )}
    </article>
  );
}
