/**
 * The logged-in session, kept in localStorage so it survives a reload.
 * The server decides whether a token is valid; the expiry check here only
 * avoids showing a logged-in screen that every request would reject.
 */

export interface User {
  id: number;
  email: string;
  role: "user" | "admin";
}

export interface Session {
  token: string;
  user: User;
}

const STORAGE_KEY = "encore.session";

export function loadSession(): Session | null {
  const stored = localStorage.getItem(STORAGE_KEY);
  if (stored === null) return null;
  try {
    const session = JSON.parse(stored) as Session;
    if (typeof session.user?.email === "string" && expiresAt(session.token) > Date.now()) {
      return session;
    }
  } catch {
    // Unreadable data is treated the same as an expired session.
  }
  clearSession();
  return null;
}

export function saveSession(session: Session): void {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(session));
}

export function clearSession(): void {
  localStorage.removeItem(STORAGE_KEY);
}

/** Milliseconds since the epoch at which a JWT expires. Throws if unreadable. */
function expiresAt(token: string): number {
  const payload = token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
  return (JSON.parse(atob(payload)) as { exp: number }).exp * 1000;
}
