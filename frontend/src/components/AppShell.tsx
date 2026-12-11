/** Header and page frame for logged-in users. */

import { Outlet } from "react-router";

import { useAuth } from "../auth/AuthContext";

export function AppShell() {
  const { user } = useAuth();
  return (
    <div className="min-h-screen">
      <header className="border-b border-line bg-panel">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-5 py-4">
          <p className="font-display text-2xl uppercase tracking-[0.2em] text-accent">Encore</p>
          <p className="min-w-0 truncate text-sm text-muted">{user?.email}</p>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-5 py-10">
        <Outlet />
      </main>
    </div>
  );
}
