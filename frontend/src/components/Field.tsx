/** Labelled inputs with one shared style. */

import { useId, type InputHTMLAttributes, type SelectHTMLAttributes } from "react";

const control =
  "mt-1.5 w-full rounded-lg border border-line bg-ink px-3 py-2.5 outline-none focus:border-accent focus:ring-2 focus:ring-accent/40";
const caption = "block text-xs font-semibold uppercase tracking-wider text-muted";

type FieldProps = InputHTMLAttributes<HTMLInputElement> & { label: string; hint?: string };

export function Field({ label, hint, ...input }: FieldProps) {
  const id = useId();
  return (
    <div>
      <label htmlFor={id} className={caption}>
        {label}
      </label>
      <input id={id} aria-describedby={hint ? `${id}-hint` : undefined} className={control} {...input} />
      {hint && (
        <p id={`${id}-hint`} className="mt-1 text-xs text-muted">
          {hint}
        </p>
      )}
    </div>
  );
}

export function SelectField({ label, children, ...select }: SelectHTMLAttributes<HTMLSelectElement> & { label: string }) {
  const id = useId();
  return (
    <div>
      <label htmlFor={id} className={caption}>
        {label}
      </label>
      <select id={id} className={control} {...select}>
        {children}
      </select>
    </div>
  );
}
