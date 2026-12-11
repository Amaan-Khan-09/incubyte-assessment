/** One event, drawn as a ticket with a tear-off stub. */

import { useId, type ReactNode } from "react";

import { categoryLabel, formatPrice, formatSeats, formatWhen } from "../../events/format";
import type { EventItem } from "../../events/types";

interface EventCardProps {
  event: EventItem;
  booking?: ReactNode;
  actions?: ReactNode;
}

export function EventCard({ event, booking, actions }: EventCardProps) {
  const titleId = useId();
  return (
    <article aria-labelledby={titleId} className="overflow-hidden rounded-2xl border border-line bg-panel">
      <div className="grid sm:grid-cols-[1fr_11rem]">
        <div className="min-w-0 p-5">
          <p className="text-xs font-bold uppercase tracking-[0.2em] text-accent">{categoryLabel(event.category)}</p>
          <h2 id={titleId} className="mt-2 break-words font-display text-2xl uppercase tracking-wide">
            {event.name}
          </h2>
          <p className="mt-3 text-sm font-semibold">{formatWhen(event.starts_at)}</p>
          <p className="break-words text-sm text-muted">{event.venue}</p>
        </div>
        <div className="flex items-center justify-between gap-2 border-t-2 border-dashed border-line p-5 sm:flex-col sm:justify-center sm:border-l-2 sm:border-t-0">
          <p className="font-display text-3xl">{formatPrice(event.price)}</p>
          <p className={`text-sm font-semibold ${event.seats_available === 0 ? "text-danger" : "text-muted"}`}>
            {formatSeats(event.seats_available)}
          </p>
        </div>
      </div>
      {booking && <div className="border-t border-line px-5 py-4">{booking}</div>}
      {actions && <div className="border-t border-line px-5 py-4">{actions}</div>}
    </article>
  );
}
