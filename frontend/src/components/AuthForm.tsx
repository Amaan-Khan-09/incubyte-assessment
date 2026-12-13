/** The email and password form shared by login and registration. */

import { useState, type FormEvent, type InputHTMLAttributes, type ReactNode } from "react";

interface AuthFormProps {
  title: string;
  submitLabel: string;
  pendingLabel: string;
  passwordAutoComplete: "current-password" | "new-password";
  passwordHint?: string;
  notice?: string;
  initialEmail?: string;
  /** Ask for the password a second time. */
  confirmPassword?: boolean;
  /** Return a message to block submission, or null to allow it. */
  validate: (email: string, password: string, confirmation: string) => string | null;
  onSubmit: (email: string, password: string) => Promise<void>;
  footer: ReactNode;
}

export function AuthForm(props: AuthFormProps) {
  const [email, setEmail] = useState(props.initialEmail ?? "");
  const [password, setPassword] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    const problem = props.validate(email.trim(), password, confirmation);
    setError(problem);
    if (problem) return;

    setPending(true);
    try {
      await props.onSubmit(email.trim(), password);
    } catch (failure) {
      setError((failure as Error).message);
      setPending(false);
    }
  }

  return (
    <>
      <h2 className="font-display text-5xl tracking-tight">{props.title}</h2>
      {props.notice && (
        <p role="status" className="mt-4 rounded-lg border border-accent/40 bg-accent/10 px-4 py-3 text-sm">
          {props.notice}
        </p>
      )}
      <form noValidate onSubmit={handleSubmit} className="mt-9 space-y-6">
        <Field label="Email" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        <Field
          label="Password"
          type="password"
          autoComplete={props.passwordAutoComplete}
          hint={props.passwordHint}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        {props.confirmPassword && (
          <Field
            label="Confirm password"
            type="password"
            autoComplete="new-password"
            value={confirmation}
            onChange={(e) => setConfirmation(e.target.value)}
          />
        )}
        {error && (
          <p role="alert" className="rounded-lg border border-danger/50 bg-danger/10 px-4 py-3 text-sm text-danger">
            {error}
          </p>
        )}
        <button
          type="submit"
          disabled={pending}
          className="w-full cursor-pointer rounded-full bg-accent px-4 py-3.5 text-sm font-bold tracking-[.08em] text-ink transition hover:-translate-y-0.5 hover:bg-[#efc995] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent disabled:cursor-wait disabled:opacity-60"
        >
          {pending ? props.pendingLabel : props.submitLabel}
        </button>
      </form>
      <p className="mt-7 border-t border-line pt-6 text-sm text-muted">{props.footer}</p>
    </>
  );
}

type FieldProps = InputHTMLAttributes<HTMLInputElement> & { label: string; hint?: string };

function Field({ label, hint, ...input }: FieldProps) {
  const id = label.toLowerCase().replaceAll(" ", "-");
  return (
    <div>
      <label htmlFor={id} className="block text-[.68rem] font-bold uppercase tracking-[.16em] text-muted">
        {label}
      </label>
      <input
        id={id}
        aria-describedby={hint ? `${id}-hint` : undefined}
        className="mt-2 w-full rounded-xl border border-line bg-paper/[.035] px-4 py-3.5 outline-none transition focus:border-accent/70 focus:bg-paper/[.06] focus:ring-2 focus:ring-accent/15"
        {...input}
      />
      {hint && (
        <p id={`${id}-hint`} className="mt-1 text-xs text-muted">
          {hint}
        </p>
      )}
    </div>
  );
}
