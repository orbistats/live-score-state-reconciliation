"""
Stable event identity derivation.

Never invent identifiers. Use only fields present in the verified source contract.
For synthetic demos we construct event_id from match_id + sequence + type.
"""

from __future__ import annotations

from .models import LiveEvent, EventType


def build_event_id(match_id: str, sequence: int, event_type: EventType | str) -> str:
    """Deterministic identity used for idempotency checks."""
    et = event_type.value if isinstance(event_type, EventType) else str(event_type)
    return f"{match_id}:{sequence}:{et}"


def is_valid_event_id(event_id: str) -> bool:
    parts = event_id.split(":")
    return len(parts) >= 3 and parts[1].isdigit()
