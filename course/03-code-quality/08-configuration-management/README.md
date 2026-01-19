# Configuration and secrets

Module 03 · Code Quality & Enterprise Project Structure · lesson 8 of 10

**Goal.** pydantic-settings, env vars, .env files, per-environment overrides, never committing secrets.

## Configuration is not code

The third factor of the **Twelve-Factor App** (2011) says: store config in the environment. Database URLs, API keys and feature flags differ per deployment (laptop, test, production) and must change without a code change. Secrets must never be committed to Git.

## pydantic-settings

`pydantic-settings` (split out of Pydantic when version 2 shipped in June 2023) loads a typed `Settings` class from environment variables and optional `.env` files. You get validation (a bad port fails at startup, not at request time), defaults and documentation in one place.

Key features used here:

- `env_prefix="APP_"` namespaces variables.
- `SecretStr` hides a value in `repr` and logs; call `.get_secret_value()` only where needed.
- **Precedence**: explicit arguments, then environment variables, then `.env`, then defaults.
- `.env.example` documents the variables with fake values; the real `.env` is git-ignored.

## Code

`settings.py` defines `Settings` (environment name, debug flag, database URL, API key, request timeout) with validators (production forbids `debug=True`), and `get_settings()` cached with `lru_cache` so the app reads configuration once. Tests use `monkeypatch.setenv` and pass `_env_file=` explicitly so they never read a developer's real `.env`.

## Habits

Fail fast on startup, never log secrets, and keep one `Settings` object created at the composition root and passed down, not imported everywhere.

## Exercises

1. Add `APP_ALLOWED_ORIGINS` as a comma-separated list.
2. Add a `staging` environment with its own default timeout.

## Run it

```bash
cd course/03-code-quality
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-configuration-management
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Twelve-Factor config (2011), pydantic-settings 2.x (Jun 2023)
