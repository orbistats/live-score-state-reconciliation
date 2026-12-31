# Orbistats Integration Guardrails

- Use only verified routes, methods, headers and response fields from https://doc.orbistats.com and the product pages under https://orbistats.com/api/.
- Live Scores: https://orbistats.com/api/live-scores-api.html
- WebSocket: https://orbistats.com/api/websocket-api.html
- Authentication commonly uses `X-Customer-Key` on relevant endpoints — confirm per route.
- Do not invent cursor fields, sequence numbers, snapshot endpoints, event types or SLAs.
- Label residual synthetic data clearly.
- Keep provider-specific parsing inside the source adapter; keep the canonical domain independent.
