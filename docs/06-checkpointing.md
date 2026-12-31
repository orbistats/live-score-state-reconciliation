# Checkpointing

The checkpoint (cursor / offset) is advanced only after the event has been durably applied to both history and the current-state projection.

This repository uses an in-memory `CheckpointStore` for demos. Production systems should use PostgreSQL or an equivalent durable store and an outbox / transaction pattern when the broker write and the database write must stay consistent.
