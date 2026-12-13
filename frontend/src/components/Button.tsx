/** Buttons with one shared style per level of importance. */

import type { ButtonHTMLAttributes } from "react";

const base =
  "cursor-pointer wrap-normal rounded-full px-5 py-2.5 text-xs font-bold uppercase tracking-[.12em] transition duration-200 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent disabled:cursor-not-allowed disabled:opacity-50";

const variants = {
  primary: "bg-accent text-ink shadow-[0_8px_28px_rgba(223,183,126,0.14)] hover:-translate-y-0.5 hover:bg-[#efc995]",
  secondary: "border border-line bg-paper/5 hover:border-accent/70 hover:text-accent",
  danger: "border border-danger/60 text-danger hover:bg-danger/10",
};

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: keyof typeof variants };

export function Button({ variant = "primary", type = "button", className = "", ...button }: ButtonProps) {
  return <button type={type} className={`${base} ${variants[variant]} ${className}`} {...button} />;
}
