"""
Simple in-memory event history store for demos.
"""

from __future__ import annotations

from typing import Dict, List

from .models import LiveEvent


class EventStore:
    def __init__(self):
        self._events: Dict[str, List[LiveEvent]] = {}

    def append(self, event: LiveEvent) -> None:
        self._events.setdefault(event.match_id, []).append(event)

    def history(self, match_id: str) -> List[LiveEvent]:
        return list(self._events.get(match_id, []))

    def all(self) -> Dict[str, List[LiveEvent]]:
        return {k: list(v) for k, v in self._events.items()}
