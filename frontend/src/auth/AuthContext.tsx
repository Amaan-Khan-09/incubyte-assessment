/** Who is logged in, and the API client that carries their token. */

import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from "react";

import { createApiClient, type ApiRequest } from "../api/client";
import { clearSession, loadSession, saveSession, type User } from "./session";

interface Auth {
  user: User | null;
  /** True after the server rejected a token, until the next login. */
  sessionExpired: boolean;
  api: ApiRequest;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<Auth | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState(loadSession);
  const [sessionExpired, setSessionExpired] = useState(false);

  const endSession = useCallback((expired: boolean) => {
    clearSession();
    setSession(null);
    setSessionExpired(expired);
  }, []);

  const api = useMemo(
    () =>
      createApiClient({
        baseUrl: import.meta.env.VITE_API_URL,
        getToken: () => session?.token ?? null,
        onUnauthorized: () => endSession(true),
      }),
    [session, endSession],
  );

  const login = useCallback(
    async (email: string, password: string) => {
      const reply = await api<{ access_token: string; user: User }>("/api/auth/login", {
        method: "POST",
        body: { email, password },
      });
      const next = { token: reply.access_token, user: reply.user };
      saveSession(next);
      setSession(next);
      setSessionExpired(false);
    },
    [api],
  );

  const register = useCallback(
    async (email: string, password: string) => {
      await api("/api/auth/register", { method: "POST", body: { email, password } });
      await login(email, password);
    },
    [api, login],
  );

  const value = useMemo<Auth>(
    () => ({
      user: session?.user ?? null,
      sessionExpired,
      api,
      login,
      register,
      logout: () => endSession(false),
    }),
    [session, sessionExpired, api, login, register, endSession],
  );

  return <AuthContext value={value}>{children}</AuthContext>;
}

export function useAuth(): Auth {
  const auth = useContext(AuthContext);
  if (!auth) throw new Error("useAuth must be used inside AuthProvider");
  return auth;
}
