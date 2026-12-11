import { EventCard } from "../components/events/EventCard";
import { useEvents } from "../events/useEvents";

export function HomePage() {
  const { events, error, reload } = useEvents("/api/events");

  return (
    <>
      <h1 className="font-display text-4xl uppercase sm:text-5xl">Upcoming events</h1>
      {error ? (
        <div role="alert" className="mt-6 rounded-2xl border border-danger/50 bg-danger/10 p-6">
          <p className="text-danger">{error}</p>
          <button type="button" onClick={reload} className="mt-3 cursor-pointer font-semibold underline">
            Try again
          </button>
        </div>
      ) : !events ? (
        <p className="mt-6 text-muted">Loading events…</p>
      ) : events.length === 0 ? (
        <p className="mt-6 rounded-2xl border border-dashed border-line bg-panel p-8 text-muted">
          No upcoming events yet.
        </p>
      ) : (
        <div className="mt-6 grid gap-5 lg:grid-cols-2">
          {events.map((event) => (
            <EventCard key={event.id} event={event} />
          ))}
        </div>
      )}
    </>
  );
}
