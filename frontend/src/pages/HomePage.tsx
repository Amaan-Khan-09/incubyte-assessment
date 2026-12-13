import { useState } from "react";

import { useResource } from "../api/useResource";
import { useAuth } from "../auth/AuthContext";
import { Button } from "../components/Button";
import { AdminActions } from "../components/events/AdminActions";
import { BookTickets } from "../components/events/BookTickets";
import { EventCard } from "../components/events/EventCard";
import { EventForm } from "../components/events/EventForm";
import { SearchForm } from "../components/events/SearchForm";
import { LoadError } from "../components/LoadError";
import { eventsPath, type Filters } from "../events/search";
import type { EventItem } from "../events/types";

export function HomePage() {
  const { user, api } = useAuth();
  const [path, setPath] = useState("/api/events");
  const { data: events, error, reload: reloadEvents } = useResource<EventItem[]>(path);
  const { data: inUse, reload: reloadCategories } = useResource<string[]>("/api/events/categories");
  const categories = inUse ?? [];
  // The id of the event being edited, "new" while adding, or null.
  const [editing, setEditing] = useState<number | "new" | null>(null);
  const isAdmin = user?.role === "admin";
  const searching = path !== "/api/events";

  // A change to events can add or remove a category.
  function reload() {
    reloadEvents();
    reloadCategories();
  }

  function search(filters: Filters) {
    setPath(eventsPath(filters));
    // Searching the same filters again should still ask the server.
    reloadEvents();
  }

  function saved() {
    setEditing(null);
    reload();
  }

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-6 border-b border-paper/10 pb-9">
        <div>
          <p className="eyebrow mb-3">The collection</p>
          <h1 className="font-display text-5xl tracking-[-.04em] sm:text-6xl">Upcoming events<span aria-hidden="true" className="text-accent">.</span></h1>
          <p className="mt-3 max-w-xl text-sm leading-relaxed text-muted sm:text-base">Great experiences have a way of staying with us. Find one worth showing up for.</p>
        </div>
        {isAdmin && <Button onClick={() => setEditing("new")}>Add event</Button>}
      </div>
      {editing === "new" && (
        <div className="mt-6">
          <EventForm
              categories={categories}
            onSave={(body) => api("/api/events", { method: "POST", body })}
            onSaved={saved}
            onCancel={() => setEditing(null)}
          />
        </div>
      )}
      <SearchForm categories={categories} onSearch={search} />
      {error ? (
        <LoadError message={error} onRetry={reloadEvents} />
      ) : !events ? (
        <p className="mt-8 text-muted">Loading events…</p>
      ) : events.length === 0 ? (
        <div className="glass-panel mt-8 rounded-[1.75rem] border border-line px-8 py-16 text-center">
          <p className="eyebrow">The stage is quiet</p>
          <p className="mt-4 font-display text-3xl text-paper">{searching ? "No events match your search." : "No upcoming events yet."}</p>
          <p className="mt-3 text-sm text-muted">{searching ? "Try a wider search to see what is coming up." : "New experiences will appear here soon."}</p>
        </div>
      ) : (
        <div className="mt-8 grid items-start gap-6 lg:grid-cols-2">
          {events.map((event) =>
            editing === event.id ? (
              <EventForm
              categories={categories}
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
                booking={<BookTickets event={event} onChanged={reloadEvents} />}
                actions={
                  isAdmin && (
                    <AdminActions
                      startsAt={event.starts_at}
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
