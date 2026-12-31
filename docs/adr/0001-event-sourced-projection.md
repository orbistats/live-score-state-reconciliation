# ADR 0001 – Event-sourced projection

## Status

Accepted

## Context

Mutable score records easily diverge under redelivery and out-of-order events.

## Decision

Model match state as a projection of an ordered event stream. State is rebuilt by applying events; the current version is the highest applied sequence.

## Consequences

Enables gap detection, recovery and full rebuildability. Requires durable event identity and careful checkpointing.
