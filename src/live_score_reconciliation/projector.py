"""
State projector – maintains current match projections.
"""

from __future__ import annotations

from typing import Dict, Optional

from .models import LiveEvent, MatchState
from .processor import EventProcessor, ProcessResult
from .gap import GapDetector
from .checkpoint import CheckpointStore
from .observability import MetricsCollector


class StateProjector:
    """
    Holds the live projection for one or many matches.
    Coordinates processor, gap detection and checkpointing.
    """

    def __init__(
        self,
        processor: Optional[EventProcessor] = None,
        gap_detector: Optional[GapDetector] = None,
        checkpoint: Optional[CheckpointStore] = None,
        metrics: Optional[MetricsCollector] = None,
    ):
        self.processor = processor or EventProcessor(metrics)
        self.gap_detector = gap_detector or GapDetector()
        self.checkpoint = checkpoint or CheckpointStore()
        self.metrics = metrics or MetricsCollector()
        self._states: Dict[str, MatchState] = {}

    def get_or_create(self, match_id: str) -> MatchState:
        if match_id not in self._states:
            self._states[match_id] = MatchState(match_id=match_id)
        return self._states[match_id]

    def apply_event(self, event: LiveEvent) -> ProcessResult:
        state = self.get_or_create(event.match_id)

        # Gap check before processing
        gap = self.gap_detector.check(event.match_id, event.sequence, state.version)
        if gap:
            state.is_uncertain = True
            self.metrics.inc("gaps_detected")
            # Still attempt to process; recovery can repair later

        result = self.processor.process(event, state)
        if result.accepted and result.new_state is not None:
            self._states[event.match_id] = result.new_state
            self.checkpoint.advance(event.match_id, event.sequence, event.event_id)
            self.metrics.inc("projected")
        return result

    def apply_batch(self, events: list[LiveEvent]) -> list[ProcessResult]:
        results = []
        for ev in sorted(events, key=lambda e: (e.match_id, e.sequence)):
            results.append(self.apply_event(ev))
        return results

    def snapshot(self, match_id: str) -> Optional[dict]:
        state = self._states.get(match_id)
        return state.to_dict() if state else None

    def all_snapshots(self) -> dict[str, dict]:
        return {mid: s.to_dict() for mid, s in self._states.items()}
