# Event Model

Every accepted live-score change is modelled as an immutable `LiveEvent`:

- `event_id` – stable identity used for idempotency
- `match_id` – the fixture the event belongs to
- `sequence` – ordering key for gap detection and version checks
- `event_type` – score_update, goal, period_start, etc.
- `timestamp` – source or receive time
- score / period / minute fields when present
- `payload` – remaining source-specific fields
- `source` – always `"synthetic"` in this repository’s samples

Never invent sequence numbers or event identities that the upstream contract does not provide. When integrating with Orbistats, map only documented fields.
