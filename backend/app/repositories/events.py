"""Storage and lookup of events."""


class DuplicateEventCode(Exception):
    """Another event, current or deleted, already uses this code."""


class EventRepository:
    def __init__(self, session) -> None:
        self._session = session

    def add(self, **details):
        raise NotImplementedError

    def get(self, event_id: int):
        raise NotImplementedError

    def find_upcoming(self, now, filters=None):
        raise NotImplementedError
