# Logging and structured logs

Module 03 · Code Quality & Enterprise Project Structure · lesson 9 of 10

**Goal.** stdlib logging, structlog JSON output, correlation IDs and log levels.

## Logs are data

Plain-text log lines are easy to write and hard to search. **Structured logging** emits each event as key/value pairs (usually JSON) so a log platform can filter by `request_id`, `user_id` or `latency_ms`.

## Building blocks

- The standard **`logging`** module (Python 2.3, 2003) provides loggers, levels (DEBUG, INFO, WARNING, ERROR, CRITICAL) and handlers.
- **structlog** (Hynek Schlawack, 2013) builds structured events on top, with a processor pipeline: add timestamp, add level, redact, render JSON.
- **Context variables** (`contextvars`, Python 3.7, 2018) carry a **correlation ID** through async code, so every line of one request shares an ID.
- **Levels**: DEBUG for developers, INFO for business events, WARNING for recoverable oddities, ERROR for failures needing attention.
