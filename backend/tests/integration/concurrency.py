"""Make requests collide on purpose, so race tests do not depend on luck."""

import time
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import text

WAITING = text(
    "SELECT count(*) FROM pg_stat_activity"
    " WHERE datname = current_database() AND wait_event_type = 'Lock'"
)


def send_together(session_factory, locked_row: str, calls: list) -> list:
    """Run `calls` at once while the row picked by `locked_row` is locked.

    The lock is released only when every call is waiting for it (or has already
    finished), so each one has read the same starting state.
    """
    with ThreadPoolExecutor(max_workers=len(calls)) as pool, session_factory() as holder:
        holder.execute(text(f"SELECT 1 FROM {locked_row} FOR UPDATE"))
        futures = [pool.submit(call) for call in calls]
        try:
            _wait_until_blocked(session_factory, futures)
        finally:
            holder.commit()
        return [future.result(timeout=10) for future in futures]


def _wait_until_blocked(session_factory, futures) -> None:
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        with session_factory() as session:
            waiting = session.scalar(WAITING)
        if waiting + sum(future.done() for future in futures) >= len(futures):
            return
        time.sleep(0.02)
    raise AssertionError("The requests did not reach the database in time.")
