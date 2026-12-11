export interface User {
  id: number;
  email: string;
  role: "user" | "admin";
}

export interface Session {
  token: string;
  user: User;
}

export function loadSession(): Session | null {
  throw new Error("not implemented");
}

export function saveSession(_session: Session): void {
  throw new Error("not implemented");
}

export function clearSession(): void {
  throw new Error("not implemented");
}
