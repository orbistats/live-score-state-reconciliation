# Contributing

Thank you for interest in improving this educational repository.

## Guidelines

1. Keep all sample data synthetic and clearly labelled.
2. Never commit API keys, tokens or real customer feed payloads.
3. Verify any Orbistats endpoint claims against current production documentation before adding them.
4. Prefer small, focused PRs with tests.
5. Document new patterns in `docs/` and update the README if the public surface changes.

## Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
```

## Code of conduct

See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
