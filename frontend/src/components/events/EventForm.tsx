/** The form for adding an event, or editing one when `event` is given. */

import { useId, useState, type FormEvent } from "react";

import { toLocalInput } from "../../events/format";
import { SUGGESTED_CATEGORIES, type EventItem } from "../../events/types";
import { useAction } from "../../api/useAction";
import { Button } from "../Button";
import { ErrorNote } from "../ErrorNote";
import { Field } from "../Field";

export interface EventFields {
  code: string;
  name: string;
  venue: string;
  category: string;
  starts_at: string;
  /** Sent as typed, so no precision is lost on the way. */
  price: string;
  /** Only when adding: afterwards seats change through "Add seats". */
  seats_available?: number;
}

interface EventFormProps {
  event?: EventItem;
  /** Categories already in use, suggested alongside the common ones. */
  categories: string[];
  onSave: (fields: EventFields) => Promise<unknown>;
  onSaved: () => void;
  onCancel: () => void;
}

export function EventForm({ event, categories, onSave, onSaved, onCancel }: EventFormProps) {
  const headingId = useId();
  const suggestionsId = useId();
  const suggestions = [...new Set([...categories, ...SUGGESTED_CATEGORIES])].sort();
  const [values, setValues] = useState(() => ({
    code: event?.code ?? "",
    name: event?.name ?? "",
    venue: event?.venue ?? "",
    category: event?.category ?? "",
    when: event ? toLocalInput(event.starts_at) : "",
    price: event ? String(event.price) : "",
    seats: "",
  }));
  const { pending, error, setError, run } = useAction();

  const bind = (key: keyof typeof values) => ({
    value: values[key],
    onChange: (change: { target: { value: string } }) => setValues({ ...values, [key]: change.target.value }),
  });

  function problem(): string | null {
    const required = [values.code, values.name, values.venue, values.category, values.when, values.price];
    if (!event) required.push(values.seats);
    if (required.some((value) => !value.trim())) return "Fill in every field.";
    if (!/^\d+(\.\d{1,2})?$/.test(values.price.trim())) return "Price must be a number with up to two decimals.";
    if (!event && !/^\d+$/.test(values.seats.trim())) return "Seats must be a whole number.";
    return null;
  }

  function submit(submission: FormEvent) {
    submission.preventDefault();
    const found = problem();
    if (found) return setError(found);

    // The input only holds minutes, so an untouched time keeps its exact value.
    const unchanged = event && values.when === toLocalInput(event.starts_at);
    const fields: EventFields = {
      code: values.code.trim(),
      name: values.name.trim(),
      venue: values.venue.trim(),
      category: values.category.trim(),
      starts_at: unchanged ? event.starts_at : new Date(values.when).toISOString(),
      price: values.price.trim(),
    };
    if (!event) fields.seats_available = Number(values.seats);
    void run(() => onSave(fields), onSaved);
  }

  return (
    <form
      noValidate
      aria-labelledby={headingId}
      onSubmit={submit}
      className="glass-panel space-y-5 rounded-[1.75rem] border border-accent/40 p-6 sm:p-8"
    >
      <h2 id={headingId} className="font-display text-3xl tracking-tight">
        {event ? "Edit event" : "Add event"}
      </h2>
      <div className="grid gap-4 sm:grid-cols-2">
        <Field label="Code" maxLength={32} {...bind("code")} />
        <Field label="Name" maxLength={200} {...bind("name")} />
        <Field label="Venue" maxLength={200} {...bind("venue")} />
        <Field
          label="Category"
          list={suggestionsId}
          maxLength={30}
          hint="Pick a suggestion or type a new one."
          {...bind("category")}
        />
        <datalist id={suggestionsId}>
          {suggestions.map((category) => (
            <option key={category} value={category} />
          ))}
        </datalist>
        <Field label="Date and time" type="datetime-local" {...bind("when")} />
        <Field label="Price (₹)" type="text" inputMode="decimal" {...bind("price")} />
        {!event && <Field label="Seats" type="text" inputMode="numeric" {...bind("seats")} />}
      </div>
      {error && <ErrorNote>{error}</ErrorNote>}
      <div className="flex gap-2">
        <Button type="submit" disabled={pending}>
          {pending ? "Saving…" : "Save event"}
        </Button>
        <Button variant="secondary" onClick={onCancel}>
          Cancel
        </Button>
      </div>
    </form>
  );
}
