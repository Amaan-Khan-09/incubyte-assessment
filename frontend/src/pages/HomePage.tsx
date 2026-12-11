import { useState } from "react";

import { useAuth } from "../auth/AuthContext";
import { Button } from "../components/Button";
import { AdminActions } from "../components/events/AdminActions";
import { BookTickets } from "../components/events/BookTickets";
import { EventCard } from "../components/events/EventCard";
import { EventForm } from "../components/events/EventForm";
import { SearchForm } from "../components/events/SearchForm";
import { eventsPath, type Filters } from "../events/search";
import { useEvents } from "../events/useEvents";

export function HomePage() {
  const { user, api } = useAuth();
  const [path, setPath] = useState("/api/events");
  const { events, error, reload } = useEvents(path);
  // The id of the event being edited, "new" while adding, or null.
  const [editing, setEditing] = useState<number | "new" | null>(null);
  const isAdmin = user?.role === "admin";
  const searching = path !== "/api/events";

  function search(filters: Filters) {
    setPath(eventsPath(filters));
    // Searching the same filters again should still ask the server.
    reload();
  }

  function saved() {
    setEditing(null);
    reload();
  }

  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="font-display text-4xl uppercase sm:text-5xl">Upcoming events</h1>
        {isAdmin && <Button onClick={() => setEditing("new")}>Add event</Button>}
      </div>
      {editing === "new" && (
        <div className="mt-6">
          <EventForm
            onSave={(body) => api("/api/events", { method: "POST", body })}
            onSaved={saved}
            onCancel={() => setEditing(null)}
          />
        </div>
      )}
      <SearchForm onSearch={search} />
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
          {searching ? "No events match your search." : "No upcoming events yet."}
        </p>
      ) : (
        <div className="mt-6 grid items-start gap-5 lg:grid-cols-2">
          {events.map((event) =>
            editing === event.id ? (
              <EventForm
                key={event.id}
                event={event}
                onSave={(body) => api(`/api/events/${event.id}`, { method: "PUT", body })}
                onSaved={saved}
                onCancel={() => setEditing(null)}
              />
            ) : (
              <EventCard
                key={event.id}
                event={event}
                booking={<BookTickets event={event} onChanged={reload} />}
                actions={
                  isAdmin && (
                    <AdminActions
                      onEdit={() => setEditing(event.id)}
                      onDelete={() => api(`/api/events/${event.id}`, { method: "DELETE" })}
                      onAddSeats={(seats) =>
                        api(`/api/events/${event.id}/add-seats`, { method: "POST", body: { seats } })
                      }
                      onChanged={reload}
                    />
                  )
                }
              />
            ),
          )}
        </div>
      )}
    </>
  );
}
