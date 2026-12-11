/** Whether a moment has arrived, updating the screen when it does. */

import { useEffect, useState } from "react";

// The longest delay setTimeout accepts; later moments are checked again then.
const LONGEST_DELAY = 2 ** 31 - 1;

export function useHasStarted(startsAt: string): boolean {
  const start = Date.parse(startsAt);
  const [now, setNow] = useState(() => Date.now());

  useEffect(() => {
    if (now >= start) return;
    const timer = setTimeout(() => setNow(Date.now()), Math.min(start - Date.now(), LONGEST_DELAY));
    return () => clearTimeout(timer);
  }, [now, start]);

  return now >= start;
}
