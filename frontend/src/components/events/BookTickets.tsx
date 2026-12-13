/** The booking control on an event card. The server has the final say on seats. */

import { useState, type FormEvent } from "react";
import { Link } from "react-router";

import { useAction } from "../../api/useAction";
import { useAuth } from "../../auth/AuthContext";
import type { Booking } from "../../bookings/types";
import { formatPrice, formatTickets, formatWhen } from "../../events/format";
import type { EventItem } from "../../events/types";
import { useHasStarted } from "../../events/useHasStarted";
import { Button } from "../Button";
import { ErrorNote } from "../ErrorNote";
import { Field } from "../Field";
import { Modal } from "../Modal";
import { BookingSummary } from "./BookingSummary";

interface BookTicketsProps {
  event: EventItem;
  /** Called after the server answers, to refresh the seat count. */
  onChanged: () => void;
}

export function BookTickets({ event, onChanged }: BookTicketsProps) {
  const { api } = useAuth();
  const started = useHasStarted(event.starts_at);
  const available = !started && event.seats_available > 0;
  const [tickets, setTickets] = useState("1");
  // The number of tickets awaiting confirmation, while that window is open.
  const [reviewing, setReviewing] = useState<number | null>(null);
  const [booked, setBooked] = useState<Booking | null>(null);
  const [showReceipt, setShowReceipt] = useState(false);
  const { pending, error, setError, run } = useAction();

  function review(submitted: FormEvent) {
    submitted.preventDefault();
    setBooked(null);
    setError(null);
    if (!/^[1-9]\d*$/.test(tickets.trim())) return setError("Enter a whole number of at least 1.");
    const count = Number(tickets);
    if (count > event.seats_available) return setError(tooMany(event.seats_available));
    setReviewing(count);
  }

  async function send(count: number) {
    try {
      return await api<Booking>(`/api/events/${event.id}/book`, { method: "POST", body: { tickets: count } });
    } finally {
      setReviewing(null);
      onChanged();
    }
  }

  function confirm(count: number) {
    void run(
      () => send(count),
      (booking) => {
        setBooked(booking);
        setShowReceipt(true);
      },
    );
  }

  return (
    <div className="space-y-3">
      <form noValidate onSubmit={review} className="flex flex-wrap items-end gap-3">
        {available && (
          <div className="w-24">
            <Field label="Tickets" type="text" inputMode="numeric" value={tickets} onChange={(e) => setTickets(e.target.value)} />
          </div>
        )}
        <Button type="submit" disabled={!available || pending}>
          Book
        </Button>
        {started && <p className="self-center text-sm text-muted">This event has started.</p>}
      </form>
      {booked && (
        <p role="status" className="text-sm font-semibold text-accent">
          Booked {formatTickets(booked.tickets)} for {formatPrice(booked.total_price)}.{" "}
          <Link to="/bookings" className="underline">
            View my bookings
          </Link>
        </p>
      )}
      {error && <ErrorNote>{error}</ErrorNote>}

      {reviewing !== null && (
        <Modal title="Confirm your booking" onClose={() => !pending && setReviewing(null)}>
          <BookingSummary
            rows={[
              ["Event", event.name],
              ["Event ID", event.id],
              ["Event code", event.code],
              ["When", formatWhen(event.starts_at)],
              ["Venue", event.venue],
              ["Tickets", reviewing],
              ["Price per ticket", formatPrice(event.price)],
              ["Total amount", formatPrice(event.price * reviewing)],
            ]}
          />
          {started && <p className="mb-4 text-sm text-danger">This event has started.</p>}
          <div className="flex justify-end gap-2">
            <Button variant="secondary" disabled={pending} onClick={() => setReviewing(null)}>
              Back
            </Button>
            <Button disabled={!available || pending} onClick={() => confirm(reviewing)}>
              Confirm booking
            </Button>
          </div>
        </Modal>
      )}

      {showReceipt && booked && (
        <Modal title="Booking confirmed" onClose={() => setShowReceipt(false)}>
          <BookingSummary
            rows={[
              ["Booking ID", booked.id],
              ["Event", booked.event.name],
              ["Event ID", booked.event.id],
              ["Event code", booked.event.code],
              ["Tickets", booked.tickets],
              ["Total amount", formatPrice(booked.total_price)],
            ]}
          />
          <div className="flex items-center justify-between gap-3">
            <Link to="/bookings" className="text-sm font-semibold text-accent underline">
              View my bookings
            </Link>
            <Button onClick={() => setShowReceipt(false)}>Done</Button>
          </div>
        </Modal>
      )}
    </div>
  );
}

// Worded as the server words it.
function tooMany(seatsLeft: number): string {
  return seatsLeft === 1 ? "Only 1 seat is left." : `Only ${seatsLeft} seats are left.`;
}
