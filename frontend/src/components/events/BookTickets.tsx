/** The booking control on an event card. The server has the final say on seats. */

import { useState, type FormEvent } from "react";
import { Link } from "react-router";

import { useAuth } from "../../auth/AuthContext";
import type { Booking } from "../../bookings/types";
import { formatPrice, formatTickets } from "../../events/format";
import type { EventItem } from "../../events/types";
import { useAction } from "../../events/useAction";
import { useHasStarted } from "../../events/useHasStarted";
import { Button } from "../Button";
import { ErrorNote } from "../ErrorNote";
import { Field } from "../Field";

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
  const [booked, setBooked] = useState<Booking | null>(null);
  const { pending, error, setError, run } = useAction();

  async function send(count: number) {
    try {
      return await api<Booking>(`/api/events/${event.id}/book`, { method: "POST", body: { tickets: count } });
    } finally {
      onChanged();
    }
  }

  function book(submitted: FormEvent) {
    submitted.preventDefault();
    setBooked(null);
    if (!/^[1-9]\d*$/.test(tickets.trim())) return setError("Enter a whole number of at least 1.");
    void run(() => send(Number(tickets)), setBooked);
  }

  return (
    <div className="space-y-3">
      <form noValidate onSubmit={book} className="flex flex-wrap items-end gap-3">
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
    </div>
  );
}
