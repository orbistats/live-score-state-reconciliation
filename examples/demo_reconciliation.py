#!/usr/bin/env python3
"""Interactive demo of live-score state reconciliation with synthetic events."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from live_score_reconciliation.projector import StateProjector
from live_score_reconciliation.recovery import RecoveryManager
from examples.synthetic_feed import generate_match_events


def main() -> None:
    print("=" * 60)
    print("  Live Score State Reconciliation – Synthetic Demo")
    print("=" * 60)

    proj = StateProjector()
    events = generate_match_events("demo-match-42")

    print(f"\nApplying {len(events)} synthetic events in order...\n")
    for ev in events:
        result = proj.apply_event(ev)
        status = "OK" if result.accepted else result.reason
        score = f"{ev.home_score}-{ev.away_score}" if ev.home_score is not None else "-"
        print(f"  seq={ev.sequence:2d}  type={ev.event_type.value:15s}  "
              f"score={score:5s}  → {status}")

    snap = proj.snapshot("demo-match-42")
    print("\nFinal projected state:")
    for k, v in snap.items():
        print(f"  {k}: {v}")

    print("\nMetrics:", proj.metrics.snapshot())
    print("\nDemo complete. All data is synthetic.")


if __name__ == "__main__":
    main()
