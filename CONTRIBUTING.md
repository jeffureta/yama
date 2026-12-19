# Contributing to `yama`

Thank you for helping improve `yama`!

## Development Setup

1. Fork the repository and create a feature branch.
2. Install dependencies:
   ```bash
   python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
   ```
3. Run the test suite before opening a pull request:
   ```bash
   .venv/bin/pytest -q --tb=short
   ```

## Guidelines

- **Explicit-Invocation Only:** Yama must only invoke Colab or write to the Obsidian vault when explicitly addressed (`@yama`, `Yama,`, `/note`).
- **No Secrets:** Never commit `.env` files, personal Obsidian vault paths, or tunnel URLs.
- **Test Coverage:** Keep unit tests passing under `tests/`.
