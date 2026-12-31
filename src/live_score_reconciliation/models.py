"""
Canonical domain models for live-score state reconciliation.

All fields that originate from a provider must be mapped only after verifying
the actual Orbistats response contract. Sample data in this repository is
synthetic and labelled as such.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional
import json


class EventType(str, Enum):
    MATCH_STATUS = "match_status"
    SCORE_UPDATE = "score_update"
    PERIOD_START = "period_start"
    PERIOD_END = "period_end"
    GOAL = "goal"
    CARD = "card"
    SUBSTITUTION = "substitution"
    CLOCK = "clock"
    UNKNOWN = "unknown"


class Period(str, Enum):
    NOT_STARTED = "not_started"
    FIRST_HALF = "first_half"
    HALF_TIME = "half_time"
    SECOND_HALF = "second_half"
    EXTRA_TIME = "extra_time"
    PENALTIES = "penalties"
    FINISHED = "finished"
    POSTPONED = "postponed"
    CANCELLED = "cancelled"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class LiveEvent:
    """
    Immutable representation of a single live-score event.

    event_id must be stable and derived from documented source identifiers.
    sequence is the ordering key used for gap detection and version checks.
    """

    event_id: str
    match_id: str
    sequence: int
    event_type: EventType
    timestamp: datetime
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    period: Optional[Period] = None
    minute: Optional[int] = None
    payload: dict[str, Any] = field(default_factory=dict)
    source: str = "synthetic"
    schema_version: str = "1.0"

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["event_type"] = self.event_type.value
        d["period"] = self.period.value if self.period else None
        d["timestamp"] = self.timestamp.isoformat()
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "LiveEvent":
        ts = data.get("timestamp")
        if isinstance(ts, str):
            ts = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        elif ts is None:
            ts = datetime.now(timezone.utc)

        return cls(
            event_id=str(data["event_id"]),
            match_id=str(data["match_id"]),
            sequence=int(data["sequence"]),
            event_type=EventType(data.get("event_type", "unknown")),
            timestamp=ts,
            home_score=data.get("home_score"),
            away_score=data.get("away_score"),
            period=Period(data["period"]) if data.get("period") else None,
            minute=data.get("minute"),
            payload=data.get("payload") or {},
            source=data.get("source", "synthetic"),
            schema_version=data.get("schema_version", "1.0"),
        )


@dataclass
class MatchState:
    """
    Current projected state of a single match.

    version is the highest sequence that has been successfully applied.
    is_uncertain is set when a gap has been detected and not yet repaired.
    """

    match_id: str
    version: int = 0
    home_score: int = 0
    away_score: int = 0
    period: Period = Period.NOT_STARTED
    minute: Optional[int] = None
    status: str = "scheduled"
    last_event_id: Optional[str] = None
    last_updated: Optional[datetime] = None
    is_uncertain: bool = False
    applied_event_ids: set[str] = field(default_factory=set)
    metadata: dict[str, Any] = field(default_factory=dict)

    def apply(self, event: LiveEvent) -> "MatchState":
        """
        Return a new state with the event applied.
        Callers must have already verified that the event is eligible
        (higher sequence, not duplicate, valid transition).
        """
        new_applied = set(self.applied_event_ids)
        new_applied.add(event.event_id)

        home = event.home_score if event.home_score is not None else self.home_score
        away = event.away_score if event.away_score is not None else self.away_score
        period = event.period if event.period is not None else self.period
        minute = event.minute if event.minute is not None else self.minute

        status = self.status
        if event.event_type == EventType.MATCH_STATUS:
            status = event.payload.get("status", status)
        elif period == Period.FINISHED:
            status = "finished"
        elif period in (Period.FIRST_HALF, Period.SECOND_HALF, Period.EXTRA_TIME):
            status = "live"

        return MatchState(
            match_id=self.match_id,
            version=event.sequence,
            home_score=home,
            away_score=away,
            period=period,
            minute=minute,
            status=status,
            last_event_id=event.event_id,
            last_updated=event.timestamp,
            is_uncertain=self.is_uncertain,
            applied_event_ids=new_applied,
            metadata=dict(self.metadata),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "match_id": self.match_id,
            "version": self.version,
            "home_score": self.home_score,
            "away_score": self.away_score,
            "period": self.period.value,
            "minute": self.minute,
            "status": self.status,
            "last_event_id": self.last_event_id,
            "last_updated": self.last_updated.isoformat() if self.last_updated else None,
            "is_uncertain": self.is_uncertain,
            "applied_count": len(self.applied_event_ids),
        }

    def scoreline(self) -> str:
        return f"{self.home_score}-{self.away_score}"
