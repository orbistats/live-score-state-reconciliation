from datetime import datetime, timezone

from live_score_reconciliation.models import LiveEvent, EventType, Period
from live_score_reconciliation.projector import StateProjector
from live_score_reconciliation.recovery import RecoveryManager
from live_score_reconciliation.identity import build_event_id


def make_event(match_id, seq, home, away):
    return LiveEvent(
        event_id=build_event_id(match_id, seq, EventType.SCORE_UPDATE),
        match_id=match_id,
        sequence=seq,
        event_type=EventType.SCORE_UPDATE,
        timestamp=datetime.now(timezone.utc),
        home_score=home,
        away_score=away,
        period=Period.FIRST_HALF,
    )


def test_full_reconciliation_with_gap_and_recovery():
    proj = StateProjector()
    recovery = RecoveryManager(proj)

    # Apply 1 and 2
    proj.apply_event(make_event("m1", 1, 1, 0))
    proj.apply_event(make_event("m1", 2, 1, 1))

    # Jump to 5 (gap of 3,4)
    r = proj.apply_event(make_event("m1", 5, 2, 1))
    assert r.accepted
    state = proj.get_or_create("m1")
    assert state.is_uncertain is True
    assert state.version == 5

    # Recover by replaying the missing window (including already-seen)
    window = [
        make_event("m1", 1, 1, 0),
        make_event("m1", 2, 1, 1),
        make_event("m1", 3, 2, 1),
        make_event("m1", 4, 2, 2),
        make_event("m1", 5, 3, 2),
    ]
    recovered = recovery.recover_from_events("m1", window)
    assert recovered.is_uncertain is False
    assert recovered.home_score == 3
    assert recovered.away_score == 2
    assert recovered.version == 5
