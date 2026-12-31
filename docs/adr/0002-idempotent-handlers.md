# ADR 0002 – Idempotent handlers

## Status

Accepted

## Decision

Every handler must be safe under redelivery. Duplicate event_ids are ignored; state mutations are never applied twice.
