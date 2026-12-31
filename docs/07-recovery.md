# Recovery

When a gap is detected:

1. Prefer source-supported snapshot or replay mechanisms if the contract exposes them.
2. Otherwise re-fetch a safe overlapping window and rely on idempotent application.
3. Clear the `is_uncertain` flag only after the window has been successfully applied.

`RecoveryManager.recover_from_events` implements the overlapping-window path used by the demos.
