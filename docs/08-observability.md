# Observability

Key signals:

| Signal | Example |
|--------|---------|
| Freshness | Age of latest received / processed event |
| Processing lag | Consumer lag, queue depth |
| Correctness | Duplicate rate, gaps, validation failures |
| Recovery | Reconnect count, recovery duration, unresolved gaps |

`MetricsCollector` provides a lightweight in-process implementation suitable for demos and unit tests. Production deployments should export OpenTelemetry metrics and traces.
