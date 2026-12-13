import { useState, type FormEvent } from "react";

import { categoryLabel } from "../../events/format";
import { NO_FILTERS, type Filters } from "../../events/search";
import { Button } from "../Button";
import { Field, SelectField } from "../Field";

interface SearchFormProps {
  /** The categories that upcoming events are in. */
  categories: string[];
  onSearch: (filters: Filters) => void;
}

export function SearchForm({ categories, onSearch }: SearchFormProps) {
  const [filters, setFilters] = useState(NO_FILTERS);

  const bind = (key: keyof Filters) => ({
    value: filters[key],
    onChange: (event: { target: { value: string } }) => setFilters({ ...filters, [key]: event.target.value }),
  });

  function submit(event: FormEvent) {
    event.preventDefault();
    onSearch(filters);
  }

  function clear() {
    setFilters(NO_FILTERS);
    onSearch(NO_FILTERS);
  }

  return (
    <form role="search" noValidate onSubmit={submit} className="glass-panel mt-8 rounded-[1.75rem] border border-line p-6 sm:p-7">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div><p className="eyebrow">Explore the calendar</p><h2 className="mt-1 font-display text-2xl">Find your event</h2></div>
        <p className="text-xs text-muted">Search by place, date, category or price</p>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Field label="Name" {...bind("name")} />
        <Field label="Venue" {...bind("venue")} />
        <SelectField label="Category" {...bind("category")}>
          <option value="">All categories</option>
          {categories.map((category) => (
            <option key={category} value={category}>
              {categoryLabel(category)}
            </option>
          ))}
        </SelectField>
        <Field label="From date" type="date" {...bind("fromDate")} />
        <Field label="To date" type="date" {...bind("toDate")} />
        <Field label="Min price (₹)" type="text" inputMode="decimal" {...bind("minPrice")} />
        <Field label="Max price (₹)" type="text" inputMode="decimal" {...bind("maxPrice")} />
        <div className="flex items-end gap-2">
          <Button type="submit">Search</Button>
          <Button variant="secondary" onClick={clear}>
            Clear
          </Button>
        </div>
      </div>
    </form>
  );
}
