from datetime import datetime, timezone

from live_score_reconciliation.models import LiveEvent, EventType, Period
from live_score_reconciliation.projector import StateProjector
from live_score_reconciliation.identity import build_event_id


def _ev(match_id, seq, home=0, away=0, et=EventType.SCORE_UPDATE):
    return LiveEvent(
        event_id=build_event_id(match_id, seq, et),
        match_id=match_id,
        sequence=seq,
        event_type=et,
        timestamp=datetime.now(timezone.utc),
        home_score=home,
        away_score=away,
        period=Period.FIRST_HALF,
    )


def test_projector_applies_in_order():
    proj = StateProjector()
    events = [_ev("m1", 1, 1, 0), _ev("m1", 2, 1, 1), _ev("m1", 3, 2, 1)]
    results = proj.apply_batch(events)
    assert all(r.accepted for r in results)
    snap = proj.snapshot("m1")
    assert snap["home_score"] == 2
    assert snap["away_score"] == 1
    assert snap["version"] == 3


def test_projector_ignores_duplicate():
    proj = StateProjector()
    e1 = _ev("m1", 1, 1, 0)
    proj.apply_event(e1)
    r = proj.apply_event(e1)
    assert not r.accepted
    assert proj.snapshot("m1")["version"] == 1
