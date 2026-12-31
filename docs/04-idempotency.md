# Idempotency

Consumers must be idempotent. The processor keeps a seen-set of `event_id` values and also checks the durable `applied_event_ids` on the current state.

Replaying the same batch (or an overlapping recovery window) must not create duplicate score mutations.

In production the seen-set should be backed by a durable uniqueness constraint or processed-event store, not only process memory.
