/** The admin's controls on an event card. */

import { useState, type FormEvent } from "react";

import { useAction } from "../../api/useAction";
import { useHasStarted } from "../../events/useHasStarted";
import { Button } from "../Button";
import { ErrorNote } from "../ErrorNote";
import { Field } from "../Field";

interface AdminActionsProps {
  /** When the event starts; after that it can only be deleted. */
  startsAt: string;
  onEdit: () => void;
  onDelete: () => Promise<unknown>;
  onAddSeats: (seats: number) => Promise<unknown>;
  /** Called after a successful change, to refresh the list. */
  onChanged: () => void;
}

export function AdminActions({ startsAt, onEdit, onDelete, onAddSeats, onChanged }: AdminActionsProps) {
  const started = useHasStarted(startsAt);
  const [chosen, setMode] = useState<"idle" | "seats" | "delete">("idle");
  const mode = started && chosen === "seats" ? "idle" : chosen;
  const [seats, setSeats] = useState("");
  const { pending, error, setError, run } = useAction();

  function change(next: typeof mode) {
    setMode(next);
    setSeats("");
    setError(null);
  }

  function done() {
    change("idle");
    onChanged();
  }

  function addSeats(event: FormEvent) {
    event.preventDefault();
    if (!/^[1-9]\d*$/.test(seats.trim())) return setError("Enter a whole number of at least 1.");
    void run(() => onAddSeats(Number(seats)), done);
  }

  return (
    <div className="space-y-3">
      {mode === "idle" && (
        <div className="flex flex-wrap gap-2">
          {!started && (
            <>
              <Button variant="secondary" onClick={onEdit}>
                Edit
              </Button>
              <Button variant="secondary" onClick={() => change("seats")}>
                Add seats
              </Button>
            </>
          )}
          <Button variant="danger" onClick={() => change("delete")}>
            Delete
          </Button>
        </div>
      )}
      {mode === "seats" && (
        <form noValidate onSubmit={addSeats} className="flex flex-wrap items-end gap-2">
          <Field label="Seats to add" type="text" inputMode="numeric" value={seats} onChange={(e) => setSeats(e.target.value)} />
          <Button type="submit" disabled={pending}>
            Add
          </Button>
          <Button variant="secondary" onClick={() => change("idle")}>
            Cancel
          </Button>
        </form>
      )}
      {mode === "delete" && (
        <div className="flex flex-wrap items-center gap-2">
          <p className="mr-2 text-sm font-semibold">Delete this event?</p>
          <Button variant="danger" disabled={pending} onClick={() => void run(onDelete, done)}>
            Yes, delete
          </Button>
          <Button variant="secondary" onClick={() => change("idle")}>
            Keep it
          </Button>
        </div>
      )}
      {error && <ErrorNote>{error}</ErrorNote>}
    </div>
  );
}
