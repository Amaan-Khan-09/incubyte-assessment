/** Buttons with one shared style per level of importance. */

import type { ButtonHTMLAttributes } from "react";

const base =
  "cursor-pointer rounded-lg px-4 py-2.5 text-sm font-bold uppercase tracking-wider transition focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent disabled:cursor-not-allowed disabled:opacity-60";

const variants = {
  primary: "bg-accent text-ink hover:brightness-110",
  secondary: "border border-line hover:border-accent hover:text-accent",
  danger: "border border-danger/60 text-danger hover:bg-danger/10",
};

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: keyof typeof variants };

export function Button({ variant = "primary", type = "button", className = "", ...button }: ButtonProps) {
  return <button type={type} className={`${base} ${variants[variant]} ${className}`} {...button} />;
}
