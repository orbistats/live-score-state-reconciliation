# Security

- Inject credentials via environment variables or a managed secret store.
- Never commit API keys, private feed samples or customer data.
- Enforce least privilege between source credentials, internal service identities and customer-facing API credentials.
- Publish only synthetic or explicitly approved sanitised samples.
- Record administrative access and credential changes without logging secrets.
