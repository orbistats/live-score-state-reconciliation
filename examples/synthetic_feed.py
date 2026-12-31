"""Synthetic live-score event generator for demos."""

from __future__ import annotations

from datetime import datetime, timezone, timedelta
from typing import Iterator, List

from live_score_reconciliation.models import LiveEvent, EventType, Period
from live_score_reconciliation.identity import build_event_id


def generate_match_events(
    match_id: str = "synth-match-001",
    goals: List[tuple[int, int, int]] | None = None,
) -> List[LiveEvent]:
    """
    goals: list of (sequence, home_score, away_score)
    Returns a realistic ordered sequence of synthetic events.
    """
    if goals is None:
        goals = [
            (1, 0, 0),
            (2, 1, 0),
            (3, 1, 0),
            (4, 1, 1),
            (5, 2, 1),
            (6, 2, 1),
            (7, 2, 2),
            (8, 3, 2),
        ]

    base = datetime.now(timezone.utc)
    events: List[LiveEvent] = []

    # Kick-off
    events.append(
        LiveEvent(
            event_id=build_event_id(match_id, 0, EventType.PERIOD_START),
            match_id=match_id,
            sequence=0,
            event_type=EventType.PERIOD_START,
            timestamp=base,
            home_score=0,
            away_score=0,
            period=Period.FIRST_HALF,
            minute=0,
            source="synthetic",
        )
    )

    for seq, home, away in goals:
        events.append(
            LiveEvent(
                event_id=build_event_id(match_id, seq, EventType.SCORE_UPDATE),
                match_id=match_id,
                sequence=seq,
                event_type=EventType.SCORE_UPDATE,
                timestamp=base + timedelta(minutes=seq * 8),
                home_score=home,
                away_score=away,
                period=Period.FIRST_HALF if seq < 5 else Period.SECOND_HALF,
                minute=seq * 8,
                source="synthetic",
            )
        )

    # Full time
    last_seq = goals[-1][0] + 1 if goals else 1
    events.append(
        LiveEvent(
            event_id=build_event_id(match_id, last_seq, EventType.PERIOD_END),
            match_id=match_id,
            sequence=last_seq,
            event_type=EventType.PERIOD_END,
            timestamp=base + timedelta(minutes=95),
            home_score=goals[-1][1] if goals else 0,
            away_score=goals[-1][2] if goals else 0,
            period=Period.FINISHED,
            minute=90,
            source="synthetic",
        )
    )
    return events
