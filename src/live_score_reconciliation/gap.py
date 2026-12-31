"""
Gap detection for sequence holes.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class Gap:
    match_id: str
    expected_next: int
    received: int
    size: int


class GapDetector:
    """
    Tracks the next expected sequence per match.
    Reports a gap when an incoming sequence is higher than expected.
    """

    def __init__(self):
        self._expected: Dict[str, int] = {}
        self._gaps: List[Gap] = []

    def check(self, match_id: str, sequence: int, current_version: int) -> Optional[Gap]:
        expected = self._expected.get(match_id, current_version + 1)
        if sequence > expected:
            gap = Gap(
                match_id=match_id,
                expected_next=expected,
                received=sequence,
                size=sequence - expected,
            )
            self._gaps.append(gap)
            # Advance expected past the received sequence so we don't
            # keep reporting the same hole forever.
            self._expected[match_id] = sequence + 1
            return gap
        if sequence == expected:
            self._expected[match_id] = sequence + 1
        return None

    def open_gaps(self) -> List[Gap]:
        return list(self._gaps)

    def clear(self) -> None:
        self._gaps.clear()
        self._expected.clear()
