/** Poster headline beside the login or registration form. */

import { Outlet } from "react-router";

export function AuthLayout() {
  return (
    <main className="mx-auto grid min-h-screen max-w-7xl items-center gap-12 px-6 py-8 lg:grid-cols-[1.2fr_0.8fr] lg:gap-20 lg:px-12">
      <section className="relative flex min-h-[24rem] flex-col justify-between overflow-hidden rounded-[2rem] border border-line/70 bg-[#1c2828] p-8 sm:p-12 lg:min-h-[42rem]">
        <div aria-hidden="true" className="pointer-events-none absolute -right-24 -top-32 h-[34rem] w-[34rem] rounded-full border border-accent/20 shadow-[0_0_0_5rem_rgba(223,183,126,0.035),0_0_0_11rem_rgba(223,183,126,0.025)]" />
        <div className="relative flex items-center justify-between gap-4">
          <p className="font-display text-3xl italic tracking-tight text-paper">encore<span className="text-accent">.</span></p>
          <span className="eyebrow border border-accent/40 px-3 py-2">The ticketing edit</span>
        </div>
        <div className="relative max-w-2xl py-12">
          <p className="eyebrow mb-5">Make room for memorable</p>
          <h1 className="font-display text-[clamp(3.6rem,6vw,6.5rem)] leading-[.96] tracking-[-.055em]">
            Be there<br />for the <em className="font-normal text-accent">moment.</em>
          </h1>
          <p className="mt-8 max-w-md text-base leading-relaxed text-paper/70 sm:text-lg">Find your next unforgettable experience. Discover events, reserve your place, and let the night unfold.</p>
        </div>
        <div className="relative flex flex-wrap items-center gap-2 border-t border-paper/15 pt-5 text-xs uppercase tracking-[.1em] text-paper/60 sm:gap-4 sm:tracking-[.2em]">
          <span>Discover</span><span className="text-accent">/</span><span>Book</span><span className="text-accent">/</span><span>Experience</span>
        </div>
      </section>
      <section className="w-full max-w-md justify-self-center py-8 lg:py-0">
        <p className="eyebrow mb-5">Your next experience starts here</p>
        <Outlet />
      </section>
    </main>
  );
}
