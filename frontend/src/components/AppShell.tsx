/** Header and page frame for logged-in users. */

import { NavLink, Outlet } from "react-router";

import { useAuth } from "../auth/AuthContext";

function navStyle({ isActive }: { isActive: boolean }) {
  return `border-b-2 py-1 ${isActive ? "border-accent text-paper" : "border-transparent text-muted hover:text-paper"}`;
}

export function AppShell() {
  const { user, logout } = useAuth();
  return (
    <div className="min-h-screen">
      <header className="border-b border-line bg-panel">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-5 py-4">
          <p className="font-display text-2xl uppercase tracking-[0.2em] text-accent">Encore</p>
          <nav className="mr-auto flex gap-5 text-sm font-semibold uppercase tracking-wider">
            <NavLink to="/" end className={navStyle}>
              Events
            </NavLink>
            <NavLink to="/bookings" className={navStyle}>
              My bookings
            </NavLink>
          </nav>
          <div className="flex min-w-0 items-center gap-3 text-sm">
            <span className="min-w-0 truncate text-muted">{user?.email}</span>
            {user?.role === "admin" && (
              <span className="rounded-full bg-accent px-2 py-0.5 text-xs font-bold uppercase text-ink">Admin</span>
            )}
            <button
              type="button"
              onClick={logout}
              className="cursor-pointer rounded-lg border border-line px-3 py-1.5 font-semibold hover:border-accent hover:text-accent focus-visible:outline-2 focus-visible:outline-accent"
            >
              Log out
            </button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-5 py-10">
        <Outlet />
      </main>
    </div>
  );
}
