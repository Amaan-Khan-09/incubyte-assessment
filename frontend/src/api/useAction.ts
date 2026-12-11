/** Tracks one change being sent to the server: whether it is pending, and why it failed. */

import { useState } from "react";

export function useAction() {
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function run<T>(action: () => Promise<T>, onSuccess: (result: T) => void) {
    setPending(true);
    setError(null);
    try {
      onSuccess(await action());
    } catch (failure) {
      setError((failure as Error).message);
    } finally {
      setPending(false);
    }
  }

  return { pending, error, setError, run };
}
