# Configuration and secrets

Module 03 · Code Quality & Enterprise Project Structure · lesson 8 of 10

**Goal.** pydantic-settings, env vars, .env files, per-environment overrides, never committing secrets.

## Configuration is not code

The third factor of the **Twelve-Factor App** (2011) says: store config in the environment. Database URLs, API keys and feature flags differ per deployment (laptop, test, production) and must change without a code change. Secrets must never be committed to Git.
