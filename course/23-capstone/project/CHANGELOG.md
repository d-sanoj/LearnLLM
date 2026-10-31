# Changelog

All notable changes to the AI Support Platform are documented here. The format follows Keep a Changelog and the
project uses Semantic Versioning.

## [Unreleased]

## [1.0.0] - 2026-10-29
### Added
- Kubernetes manifests with probes and autoscaling, and an on-call runbook.
- Load-test scenarios (Locust) and an in-process smoke load test.
- CI workflow: lint, types, tests, evaluation gate and image build.
- Production Dockerfile and compose stack with Prometheus.
- Server-rendered chat and ticket admin pages.
### Changed
- The chat page shows citations with article headings and paths (found while rehearsing the demo).
### Fixed
- Development login is unavailable outside `SP_ENV=dev` (found while rehearsing the demo).

## [0.3.0] - 2026-10-22
### Added
- LoRA intent router with a dry-run training path and evaluation gate.
- PII redaction and prompt-injection screening for questions; authorisation tests.
- Per-tenant rate limits, semantic cache and an ingestion job queue.
- Structured logs, traces and Prometheus metrics.
- Golden-set evaluation with a CI gate.

## [0.2.0] - 2026-10-17
### Added
- Agent with knowledge search, ticket status and ticket creation behind approval.
- `/ask` and `/ask/stream` with citations and refusals.
- LLM gateway module with retries, fallback, caching and budgets.
- Hybrid retrieval (dense + BM25, reciprocal rank fusion, reranking).
- Idempotent document ingestion.

## [0.1.0] - 2026-10-14
### Added
- Charter, requirements, architecture and ADRs.
- Project scaffold, domain model with migrations, OIDC-style authentication.
