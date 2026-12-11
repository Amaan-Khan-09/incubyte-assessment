/** Poster headline beside the login or registration form. */

import { Outlet } from "react-router";

export function AuthLayout() {
  return (
    <main className="mx-auto grid min-h-screen max-w-6xl items-center gap-10 px-5 py-10 lg:grid-cols-[1.2fr_1fr]">
      <section>
        <p className="font-display text-2xl uppercase tracking-[0.3em] text-accent">Encore</p>
        <h1 className="mt-3 font-display text-5xl uppercase leading-[1.05] sm:text-7xl">
          Live nights,
          <br />
          booked in <span className="text-accent">seconds</span>
        </h1>
        <p className="mt-5 max-w-md text-lg text-muted">Concerts, conferences, sport and theatre in one place.</p>
      </section>
      <section className="rounded-2xl border border-line bg-panel p-6 shadow-2xl shadow-black/40 sm:p-8">
        <Outlet />
      </section>
    </main>
  );
}
