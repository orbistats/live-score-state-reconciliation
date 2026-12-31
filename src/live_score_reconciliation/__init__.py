"""
Live Score State Reconciliation
Enterprise patterns for real-time sports state management.
"""

__version__ = "0.1.0"

from .models import MatchState, LiveEvent, EventType, Period
from .processor import EventProcessor
from .projector import StateProjector
from .checkpoint import CheckpointStore
from .gap import GapDetector
from .recovery import RecoveryManager
from .observability import MetricsCollector

__all__ = [
    "MatchState",
    "LiveEvent",
    "EventType",
    "Period",
    "EventProcessor",
    "StateProjector",
    "CheckpointStore",
    "GapDetector",
    "RecoveryManager",
    "MetricsCollector",
]
