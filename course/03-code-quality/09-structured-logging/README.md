# Logging and structured logs

Module 03 · Code Quality & Enterprise Project Structure · lesson 9 of 10

**Goal.** stdlib logging, structlog JSON output, correlation IDs and log levels.

## Logs are data

Plain-text log lines are easy to write and hard to search. **Structured logging** emits each event as key/value pairs (usually JSON) so a log platform can filter by `request_id`, `user_id` or `latency_ms`.
