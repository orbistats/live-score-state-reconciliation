"""
Recovery strategies after gaps or uncertain checkpoints.
"""

from __future__ import annotations

from typing import List

from .models import LiveEvent, MatchState
from .projector import StateProjector


class RecoveryManager:
    """
    Provides safe recovery helpers.

    When the source contract supports snapshots or replay, use those.
    Otherwise re-fetch a safe overlapping window and rely on idempotency.
    """

    def __init__(self, projector: StateProjector):
        self.projector = projector

    def recover_from_events(
        self,
        match_id: str,
        events: List[LiveEvent],
        *,
        clear_uncertain: bool = True,
    ) -> MatchState:
        """
        Rebuild projection from a sorted recovery window.
        Resets the match state and re-applies events with force_replay
        so intermediate sequences can correct an earlier jump.
        """
        self.projector._states[match_id] = MatchState(match_id=match_id)
        self.projector.processor.reset_seen()

        for ev in sorted(events, key=lambda e: e.sequence):
            if ev.match_id != match_id:
                continue
            state = self.projector.get_or_create(match_id)
            result = self.projector.processor.process(ev, state, force_replay=True)
            if result.accepted and result.new_state is not None:
                self.projector._states[match_id] = result.new_state
                self.projector.checkpoint.advance(match_id, ev.sequence, ev.event_id)

        if clear_uncertain:
            state = self.projector.get_or_create(match_id)
            state.is_uncertain = False
            self.projector._states[match_id] = state
        return self.projector.get_or_create(match_id)

    def mark_uncertain(self, match_id: str) -> None:
        state = self.projector.get_or_create(match_id)
        state.is_uncertain = True
