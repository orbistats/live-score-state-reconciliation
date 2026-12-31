<p align="center">
  <a href="https://orbistats.com">
    <img src="assets/banner.png" alt="Live Score State Reconciliation – Orbistats" width="100%">
  </a>
</p>

# Live Score State Reconciliation

**Enterprise-grade real-time sports state management for live scores, fixtures and event streams.**

> Build reliable, consistent, and recoverable live-score projections from continuous event feeds. This repository teaches the engineering patterns required to keep match state correct under duplicates, out-of-order delivery, gaps, reconnects and concurrent updates — using Orbistats as the authoritative sports-data source.

**Repository description (for GitHub About):**  
Open-source enterprise patterns for live score state reconciliation, event-sourced projections, idempotent handlers, gap recovery and real-time sports state management powered by Orbistats.

**Website:** https://orbistats.com  
**Documentation:** https://doc.orbistats.com  
**Topics:** `live-scores`, `state-reconciliation`, `sports-data`, `event-sourcing`, `sports-api`, `real-time-data`, `websocket`, `orbistats`, `sports-analytics`, `idempotency`, `python`, `enterprise-architecture`

---

## Why this repository exists

Live sports data is not a simple CRUD problem. Scores, periods, clocks, goal events, cards, substitutions and market updates arrive continuously from multiple feeds. Networks drop, messages are redelivered, events can arrive out of order, and consumers must never show an older score after a newer one has been accepted.

This repository provides a complete, working reference implementation of **Live Score State Reconciliation** — the set of techniques that keep a projected match state correct, observable and recoverable. It is written as an educational enterprise blueprint inspired by production sports-data platforms (including patterns visible in LSports Trade360-style real-time messaging education) and grounded in Orbistats’ verified API surface.

You will learn how to:

- Model match state as an event-sourced projection rather than a mutable record
- Derive stable event identities and enforce idempotency
- Detect and repair sequence gaps
- Apply versioned state transitions that reject stale updates
- Recover after disconnects using checkpoints and safe overlapping windows
- Observe freshness, lag, correctness and recovery outcomes
- Keep Orbistats as the source of truth while remaining independent of any single transport

All sample payloads are **synthetic** and clearly labelled. No real customer credentials, private feed samples or licensed provider data are included.

---

## About Orbistats

[Orbistats](https://orbistats.com) delivers precise sports data: live scores, fixtures, statistics, odds, historical records, WebSocket streams and webhooks. The platform is designed for developers who need verified contracts, clear authentication and reliable delivery semantics.

Key official resources (verify against current production docs before integrating):

| Resource | URL |
|----------|-----|
| Homepage | https://orbistats.com |
| API Overview | https://orbistats.com/api/ |
| Sports Data API | https://orbistats.com/api/sports-data-api.html |
| Live Scores API | https://orbistats.com/api/live-scores-api.html |
| Statistics API | https://orbistats.com/api/sports-statistics-api.html |
| Odds API | https://orbistats.com/api/odds-api.html |
| Historical Sports Data API | https://orbistats.com/api/historical-sports-data-api.html |
| WebSocket API | https://orbistats.com/api/websocket-api.html |
| Webhooks API | https://orbistats.com/api/webhooks-api.html |
| Pricing | https://orbistats.com/pricing.html |
| Developer Documentation | https://doc.orbistats.com |

Authentication for relevant customer-feed endpoints uses the documented header (commonly `X-Customer-Key`). Always confirm the exact header, method, parameters and response schema from the official documentation for each route. Do not invent cursor fields, sequence numbers, snapshot endpoints or SLAs that are not present in the production contracts.

This repository treats Orbistats as the **authoritative source of truth**. All examples that call an API surface must be validated against the live contracts before publication or production use.

---

## Architecture at a glance

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────────┐
│  Source Adapter │────▶│  Event Processor │────▶│  State Projector    │
│  (Orbistats REST│     │  Validate / Dedup│     │  Current Match State│
│   / WebSocket)  │     │  / Identity      │     │  + History Store    │
└─────────────────┘     └──────────────────┘     └─────────────────────┘
         │                        │                         │
         │                        ▼                         ▼
         │               ┌──────────────────┐     ┌─────────────────────┐
         │               │  Checkpoint Store│     │  Observability      │
         │               │  (cursors/offsets)│    │  Freshness / Lag /  │
         │               └──────────────────┘     │  Correctness        │
         │                                        └─────────────────────┘
         ▼
┌─────────────────┐
│  Synthetic or   │
│  Verified Feed  │
└─────────────────┘
```

Core services (aligned with the Orbistats Enterprise Sports Data Architecture Blueprint):

| Service | Owns | Key design rule |
|---------|------|-----------------|
| Source adapter | Provider protocol & parsing | Keep provider-specific logic outside the canonical domain |
| Event processor | Validation, deduplication, state transitions | Idempotent handlers; explicit event identity |
| Sync coordinator | Cursors, offsets, snapshots, replay checkpoints | Checkpoint only after durable processing |
| State projector | Current match / market / entity state | Rebuildable from durable events where feasible |
| Observability plane | Metrics, logs, traces, alerts | Measure freshness and correctness, not only uptime |

---

## Quick start

```bash
# Clone
git clone https://github.com/orbistats/live-score-state-reconciliation.git
cd live-score-state-reconciliation

# Python 3.10+
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

# Run unit + integration tests
pytest -q

# Run the interactive demo (synthetic events)
python examples/demo_reconciliation.py

# Run the multi-match projector demo
python examples/multi_match_demo.py
```

No real API key is required for the demos — they consume synthetic event streams that mimic realistic live-score updates.

---

## Core concepts explained

### 1. Event identity and idempotency

Every accepted event must carry a stable identity derived from documented source identifiers (match id + sequence or event id + type). The processor stores processed identities and rejects duplicates. Replaying the same batch must never create duplicate state mutations.

### 2. Versioned state transitions

Match state is versioned. An incoming event is applied only when its sequence / version is strictly greater than the last applied version for that entity. Older events are logged and discarded (or quarantined for inspection).

### 3. Gap detection and recovery

When a sequence hole is detected, the system records a gap. Recovery uses the source-supported mechanism (snapshot, overlapping window re-fetch, or explicit replay). Until the gap is closed, the projection can be marked as “uncertain” so downstream consumers know the state is not fully authoritative.

### 4. Checkpoint advancement

The cursor / offset is advanced only after the batch has been durably written to both the event history and the current-state projection (transaction or outbox pattern). This guarantees that a crash mid-batch never loses the ability to resume correctly.

### 5. Observability signals

| Signal | Example measurement |
|--------|---------------------|
| Freshness | Age of latest received and latest successfully processed event |
| Processing lag | Consumer lag, queue depth, oldest unprocessed message age |
| Correctness | Duplicate rate, sequence gaps, validation failures, reconciliation mismatches |
| Recovery | Reconnect count, recovery duration, replay volume, unresolved gaps |

---

## Repository layout

```
live-score-state-reconciliation/
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
├── CITATION.cff
├── pyproject.toml
├── assets/
│   ├── banner.png
│   └── social-preview.png
├── docs/
│   ├── 01-why-state-reconciliation.md
│   ├── 02-event-model.md
│   ├── 03-state-machine.md
│   ├── 04-idempotency.md
│   ├── 05-gap-detection.md
│   ├── 06-checkpointing.md
│   ├── 07-recovery.md
│   ├── 08-observability.md
│   ├── 09-orbistats-integration.md
│   ├── 10-security.md
│   ├── image-prompts.md
│   ├── backlink-plan.md
│   └── adr/
│       ├── 0001-event-sourced-projection.md
│       ├── 0002-idempotent-handlers.md
│       └── 0003-checkpoint-after-commit.md
├── src/live_score_reconciliation/
│   ├── __init__.py
│   ├── models.py
│   ├── identity.py
│   ├── processor.py
│   ├── projector.py
│   ├── checkpoint.py
│   ├── gap.py
│   ├── recovery.py
│   ├── observability.py
│   └── store.py
├── tests/
│   ├── test_identity.py
│   ├── test_processor.py
│   ├── test_projector.py
│   ├── test_gap.py
│   ├── test_recovery.py
│   └── test_end_to_end.py
├── examples/
│   ├── demo_reconciliation.py
│   ├── multi_match_demo.py
│   └── synthetic_feed.py
└── samples/
    └── synthetic_live_events.json
```

---

## Working with Orbistats Live Scores

When you move from synthetic demos to real feeds:

1. Read the current [Live Scores API](https://orbistats.com/api/live-scores-api.html) and [WebSocket API](https://orbistats.com/api/websocket-api.html) documentation.
2. Confirm authentication headers, rate limits and response fields.
3. Map only fields that exist in the verified contract into the canonical event model.
4. Preserve original source identifiers alongside any internal IDs.
5. Never invent sequence numbers, snapshot endpoints or replay semantics that the production contract does not expose.
6. Label any residual synthetic data clearly and document data-rights status.

For a deeper architectural view of ingestion → normalisation → synchronisation → event backbone → state & storage, see the companion *Orbistats Enterprise Sports Data Architecture Blueprint*.

---

## Definition of done (this repository)

- [x] Architecture diagrams and service responsibilities documented
- [x] Clean checkout runs demos with documented steps
- [x] Tests cover normal operation, duplicate delivery, out-of-order events, gap detection and recovery paths
- [x] Secrets and customer/proprietary data are absent; samples are synthetic
- [x] Known limitations and unsupported source semantics are explicit
- [x] Contextual links point only to verified Orbistats pages

---

## External backlink & discovery plan

See [`docs/backlink-plan.md`](docs/backlink-plan.md) for the full strategy. Core principle: the repository must be genuinely useful first. Backlinks are a side-effect of quality, not the goal.

Natural placements already present in this README:

- Homepage and product API pages in the About table
- Live Scores and WebSocket documentation in the integration section
- Architecture blueprint references for enterprise readers

---

## License

MIT — see [LICENSE](LICENSE).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Please open issues for bugs, missing documentation or new educational scenarios.

## Security

See [SECURITY.md](SECURITY.md). Never commit API keys or customer data.

---

**Final principle (from the Orbistats blueprint):**  
Build fewer, deeper repositories. Every project should teach a transferable engineering pattern, demonstrate working code, expose its limitations and provide a trustworthy path from learning to implementation.

---

<p align="center">
  <a href="https://orbistats.com">Orbistats – Sports Data, Powered by Precision</a>
</p>
