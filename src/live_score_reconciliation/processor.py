"""
Event processor: validation, deduplication and eligibility checks.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, Set

from .models import LiveEvent, MatchState, EventType
from .observability import MetricsCollector


@dataclass
class ProcessResult:
    accepted: bool
    reason: str
    event: Optional[LiveEvent] = None
    new_state: Optional[MatchState] = None


class EventProcessor:
    """
    Idempotent event processor.

    - Rejects events with missing required fields
    - Rejects duplicates by event_id
    - Rejects out-of-order (sequence <= current version) unless force_replay
    - Applies only when the transition is valid
    """

    def __init__(self, metrics: Optional[MetricsCollector] = None):
        self.metrics = metrics or MetricsCollector()
        self._seen: Set[str] = set()

    def process(
        self,
        event: LiveEvent,
        current: MatchState,
        *,
        force_replay: bool = False,
    ) -> ProcessResult:
        # Basic validation
        if not event.event_id or not event.match_id:
            self.metrics.inc("validation_failures")
            return ProcessResult(False, "missing_identity", event)

        if event.match_id != current.match_id:
            self.metrics.inc("validation_failures")
            return ProcessResult(False, "match_id_mismatch", event)

        # Duplicate check
        if event.event_id in self._seen or event.event_id in current.applied_event_ids:
            self.metrics.inc("duplicates")
            return ProcessResult(False, "duplicate", event)

        # Ordering / version check
        if not force_replay and event.sequence <= current.version:
            self.metrics.inc("out_of_order")
            return ProcessResult(False, "stale_sequence", event)

        # Accept
        self._seen.add(event.event_id)
        new_state = current.apply(event)
        self.metrics.inc("accepted")
        self.metrics.set_gauge("last_sequence", event.sequence)
        return ProcessResult(True, "applied", event, new_state)

    def reset_seen(self) -> None:
        """Clear in-memory seen set (useful between test cases)."""
        self._seen.clear()
