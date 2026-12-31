from datetime import datetime, timezone

from live_score_reconciliation.models import LiveEvent, MatchState, EventType, Period
from live_score_reconciliation.processor import EventProcessor
from live_score_reconciliation.identity import build_event_id


def _event(match_id: str, seq: int, et: EventType = EventType.SCORE_UPDATE, **kwargs):
    return LiveEvent(
        event_id=build_event_id(match_id, seq, et),
        match_id=match_id,
        sequence=seq,
        event_type=et,
        timestamp=datetime.now(timezone.utc),
        home_score=kwargs.get("home", 0),
        away_score=kwargs.get("away", 0),
        period=kwargs.get("period", Period.FIRST_HALF),
    )


def test_accept_first_event():
    proc = EventProcessor()
    state = MatchState(match_id="m1")
    ev = _event("m1", 1, home=1, away=0)
    result = proc.process(ev, state)
    assert result.accepted
    assert result.new_state.home_score == 1
    assert result.new_state.version == 1


def test_reject_duplicate():
    proc = EventProcessor()
    state = MatchState(match_id="m1")
    ev = _event("m1", 1, home=1)
    r1 = proc.process(ev, state)
    assert r1.accepted
    r2 = proc.process(ev, r1.new_state)
    assert not r2.accepted
    assert r2.reason == "duplicate"


def test_reject_stale():
    proc = EventProcessor()
    state = MatchState(match_id="m1", version=5)
    ev = _event("m1", 3, home=2)
    result = proc.process(ev, state)
    assert not result.accepted
    assert result.reason == "stale_sequence"
