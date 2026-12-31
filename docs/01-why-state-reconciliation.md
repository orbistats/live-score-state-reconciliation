# Why State Reconciliation?

Live sports feeds continuously emit score updates, period changes, goals, cards and clock ticks. Networks drop packets, brokers redeliver messages, and consumers can receive events out of order.

Without deliberate reconciliation logic you will eventually:

- Display an older score after a newer one has already been shown
- Double-count a goal after a redelivery
- Lose track of the match clock after a reconnect
- Be unable to explain why two downstream systems disagree

State reconciliation is the discipline of turning an unordered, potentially lossy stream of events into a single, consistent, versioned projection that downstream applications can trust.

This repository focuses on the engineering patterns required for that guarantee, using synthetic events that mimic realistic live-score traffic and treating Orbistats as the authoritative source of truth for real integrations.
