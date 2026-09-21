# Changelog

All notable changes to the AI Support Platform are documented here. The format follows Keep a Changelog and the project uses Semantic Versioning.

## [Unreleased]

### Added
- Per-tenant rate limits with `Retry-After`.

## [1.2.0] - 2026-09-14

### Added
- Streaming answers over Server-Sent Events.
- Evaluation gate in CI: groundedness must stay at or above 85 %.

### Changed
- Triage prompt v4: summary limited to 200 characters (eval: agreement 86 % → 88 %).

## [1.1.1] - 2026-09-02

### Fixed
- Gateway returned 500 instead of 504 on triage timeouts.

## [1.1.0] - 2026-08-20

### Added
- Hybrid retrieval with tenant filter.

## [1.0.0] - 2026-08-06

### Added
- Ticket and triage services, gateway, JWT authentication.
