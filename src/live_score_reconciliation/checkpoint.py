"""
Checkpoint store – durable cursor / offset tracking.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional
from datetime import datetime, timezone


@dataclass
class Checkpoint:
    match_id: str
    sequence: int
    event_id: str
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class CheckpointStore:
    """
    In-memory checkpoint store for demos and tests.
    In production replace with PostgreSQL / Redis with durable writes.
    Advance only after the batch is durably applied.
    """

    def __init__(self):
        self._checkpoints: Dict[str, Checkpoint] = {}

    def advance(self, match_id: str, sequence: int, event_id: str) -> Checkpoint:
        cp = Checkpoint(match_id=match_id, sequence=sequence, event_id=event_id)
        self._checkpoints[match_id] = cp
        return cp

    def get(self, match_id: str) -> Optional[Checkpoint]:
        return self._checkpoints.get(match_id)

    def last_sequence(self, match_id: str) -> int:
        cp = self.get(match_id)
        return cp.sequence if cp else 0
