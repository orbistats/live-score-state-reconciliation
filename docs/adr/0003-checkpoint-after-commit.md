# ADR 0003 – Checkpoint after commit

## Status

Accepted

## Decision

Advance the cursor / offset only after the batch has been durably written to event history and the current-state projection. Prefer a transaction or outbox pattern in production.
