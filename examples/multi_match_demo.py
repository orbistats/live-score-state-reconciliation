#!/usr/bin/env python3
"""Multi-match projector demo with intentional gap + recovery."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from live_score_reconciliation.projector import StateProjector
from live_score_reconciliation.recovery import RecoveryManager
from examples.synthetic_feed import generate_match_events


def main() -> None:
    print("=" * 60)
    print("  Multi-Match Reconciliation Demo (with gap recovery)")
    print("=" * 60)

    proj = StateProjector()
    recovery = RecoveryManager(proj)

    # Two matches
    m1 = generate_match_events("match-A")
    m2 = generate_match_events("match-B", goals=[(1, 0, 0), (2, 0, 1), (3, 1, 1)])

    # Apply m1 fully
    for ev in m1:
        proj.apply_event(ev)

    # Apply m2 with a gap (skip sequence 2)
    for ev in m2:
        if ev.sequence == 2:
            continue  # intentional gap
        proj.apply_event(ev)

    print("\nAfter partial apply:")
    for mid, snap in proj.all_snapshots().items():
        print(f"  {mid}: {snap['home_score']}-{snap['away_score']}  "
              f"v={snap['version']}  uncertain={snap['is_uncertain']}")

    # Recover match-B by replaying full window
    print("\nRecovering match-B...")
    recovery.recover_from_events("match-B", m2)

    print("\nAfter recovery:")
    for mid, snap in proj.all_snapshots().items():
        print(f"  {mid}: {snap['home_score']}-{snap['away_score']}  "
              f"v={snap['version']}  uncertain={snap['is_uncertain']}")

    print("\nMetrics:", proj.metrics.snapshot())
    print("\nAll data synthetic.")


if __name__ == "__main__":
    main()
