# State Machine

`MatchState` is the current projection:

- `version` – highest sequence successfully applied
- `home_score` / `away_score`
- `period` / `minute` / `status`
- `is_uncertain` – true while a gap remains open
- `applied_event_ids` – set used for durable idempotency

Transitions are applied only when:

1. The event is not a duplicate
2. Its sequence is greater than the current version
3. Basic validation passes

The projector never mutates state in place; it returns a new `MatchState` instance.
