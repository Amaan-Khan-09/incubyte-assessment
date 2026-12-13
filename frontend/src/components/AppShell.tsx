/** Header and page frame for logged-in users. */

import { NavLink, Outlet } from "react-router";

import { useAuth } from "../auth/AuthContext";

function navStyle({ isActive }: { isActive: boolean }) {
  return `whitespace-nowrap rounded-full px-2.5 py-2 text-xs font-semibold transition sm:px-4 sm:tracking-[.08em] ${isActive ? "bg-paper text-ink" : "text-muted hover:bg-paper/10 hover:text-paper"}`;
}

export function AppShell() {
  const { user, logout } = useAuth();
  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-20 border-b border-paper/10 bg-ink/90 backdrop-blur-xl">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center gap-x-2 gap-y-3 px-4 py-4 sm:gap-x-8 sm:px-6 lg:px-12">
          <p className="font-display text-2xl italic tracking-tight text-paper sm:text-3xl">encore<span className="text-accent">.</span></p>
          <nav className="mr-auto flex items-center gap-1" aria-label="Main navigation">
            <NavLink to="/" end className={navStyle}>
              Events
            </NavLink>
            <NavLink to="/bookings" className={navStyle}>
              My bookings
            </NavLink>
          </nav>
          <div className="ml-auto flex min-w-0 items-center gap-3 text-xs sm:ml-0">
            <span className="hidden max-w-[12rem] truncate text-muted sm:inline">{user?.email}</span>
            {user?.role === "admin" && (
              <span className="hidden rounded-full border border-accent/50 px-3 py-1 sm:inline text-[.65rem] font-bold uppercase tracking-[.14em] text-accent">Admin</span>
            )}
            <button
              type="button"
              onClick={logout}
              className="cursor-pointer whitespace-nowrap rounded-full border border-line px-3 py-2 font-semibold sm:px-4 transition hover:border-accent hover:text-accent focus-visible:outline-2 focus-visible:outline-accent"
            >
              Log out
            </button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-7xl px-6 py-10 lg:px-12 lg:py-14">
        <Outlet />
      </main>
    </div>
  );
}
