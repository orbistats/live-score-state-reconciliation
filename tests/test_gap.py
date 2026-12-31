from live_score_reconciliation.gap import GapDetector


def test_no_gap_on_sequential():
    gd = GapDetector()
    assert gd.check("m1", 1, 0) is None
    assert gd.check("m1", 2, 1) is None
    assert gd.open_gaps() == []


def test_detect_gap():
    gd = GapDetector()
    gd.check("m1", 1, 0)
    gap = gd.check("m1", 4, 1)  # expected 2, received 4
    assert gap is not None
    assert gap.size == 2
    assert gap.expected_next == 2
    assert gap.received == 4
