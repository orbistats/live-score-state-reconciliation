from live_score_reconciliation.identity import build_event_id, is_valid_event_id
from live_score_reconciliation.models import EventType


def test_build_event_id():
    eid = build_event_id("m1", 5, EventType.GOAL)
    assert eid == "m1:5:goal"
    assert is_valid_event_id(eid)


def test_invalid_id():
    assert not is_valid_event_id("bad")
    assert not is_valid_event_id("a:b")
