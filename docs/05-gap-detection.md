# Gap Detection

`GapDetector` tracks the next expected sequence per match. When an incoming sequence is higher than expected, a `Gap` is recorded and the projection is marked `is_uncertain`.

Gap size and expected/received sequences are retained for recovery and observability.
