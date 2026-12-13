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
    <article aria-labelledby={titleId} className="glass-panel wrap-anywhere overflow-hidden rounded-[1.75rem] border border-line transition duration-300 hover:-translate-y-1 hover:border-accent/50 hover:shadow-[0_24px_65px_rgba(0,0,0,.32)]">
      <div data-category={event.category} className="event-art flex min-h-36 items-end justify-between gap-4 px-6 py-5">
        <span className="relative z-10 rounded-full border border-paper/40 bg-ink/20 px-3 py-1.5 text-[.65rem] font-bold uppercase tracking-[.16em] text-paper backdrop-blur-sm">{categoryLabel(event.category)}</span>
        <span aria-hidden="true" className="relative z-10 shrink-0 font-display text-5xl italic text-paper/55">e.</span>
      </div>
      <div className="grid sm:grid-cols-[minmax(0,1fr)_minmax(11rem,auto)]">
        <div className="min-w-0 p-6">
          <p className="eyebrow">An experience by encore</p>
          <h2 id={titleId} className="mt-3 font-display text-3xl leading-tight tracking-[-.03em]">
            {event.name}
          </h2>
          <p className="mt-5 text-sm font-semibold text-paper/90">{formatWhen(event.starts_at)}</p>
          <p className="mt-1 text-sm text-muted">{event.venue}</p>
        </div>
        <div className="flex flex-wrap items-center justify-between gap-2 border-t border-dashed border-line p-6 sm:flex-col sm:justify-center sm:border-l sm:border-t-0">
          <div><p className="eyebrow mb-2">Price</p><p className="whitespace-nowrap font-display text-3xl">{formatPrice(event.price)}</p></div>
          <p className={`text-sm font-semibold ${event.seats_available === 0 ? "text-danger" : "text-muted"}`}>
            {formatSeats(event.seats_available)}
          </p>
        </div>
      </div>
      {booking && <div className="border-t border-line bg-ink/25 px-6 py-5">{booking}</div>}
      {actions && <div className="border-t border-line px-6 py-5">{actions}</div>}
    </article>
  );
}
