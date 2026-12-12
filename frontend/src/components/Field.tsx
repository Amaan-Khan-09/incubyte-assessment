/** Labelled inputs with one shared style. */

import { useId, type InputHTMLAttributes, type SelectHTMLAttributes } from "react";

const control =
  "mt-2 w-full rounded-xl border border-line bg-paper/[.035] px-4 py-3 text-paper outline-none transition placeholder:text-muted/60 focus:border-accent/70 focus:bg-paper/[.06] focus:ring-2 focus:ring-accent/15";
const caption = "block text-[.68rem] font-bold uppercase tracking-[.16em] text-muted";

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
