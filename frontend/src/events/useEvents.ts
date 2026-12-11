/** Loads a list of events, ignoring replies that a newer request has replaced. */

import { useCallback, useEffect, useState } from "react";

import { useAuth } from "../auth/AuthContext";
import type { EventItem } from "./types";

interface Result {
  path: string;
  events: EventItem[];
  error: string | null;
}

export function useEvents(path: string) {
  const { api } = useAuth();
  const [result, setResult] = useState<Result | null>(null);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let current = true;
    api<EventItem[]>(path).then(
      (events) => current && setResult({ path, events, error: null }),
      (failure: Error) => current && setResult({ path, events: [], error: failure.message }),
    );
    return () => {
      current = false;
    };
  }, [api, path, attempt]);

  const reload = useCallback(() => setAttempt((value) => value + 1), []);
  // A result for another path is stale, so this one is still loading.
  const loaded = result?.path === path ? result : null;

  return { events: loaded?.events ?? null, error: loaded?.error ?? null, reload };
}
