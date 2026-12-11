/** Loads what is at a path, ignoring replies that a newer request has replaced. */

import { useCallback, useEffect, useState } from "react";

import { useAuth } from "../auth/AuthContext";

interface Result<T> {
  path: string;
  data: T | null;
  error: string | null;
}

export function useResource<T>(path: string) {
  const { api } = useAuth();
  const [result, setResult] = useState<Result<T> | null>(null);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let current = true;
    api<T>(path).then(
      (data) => current && setResult({ path, data, error: null }),
      (failure: Error) => current && setResult({ path, data: null, error: failure.message }),
    );
    return () => {
      current = false;
    };
  }, [api, path, attempt]);

  const reload = useCallback(() => setAttempt((value) => value + 1), []);
  // A result for another path is stale, so this one is still loading.
  const loaded = result?.path === path ? result : null;

  return { data: loaded?.data ?? null, error: loaded?.error ?? null, reload };
}
