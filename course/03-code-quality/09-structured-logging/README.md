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

## Rules for production logs

1. One event per line, machine-parseable.
2. Include a correlation ID on every line of a request.
3. Never log secrets or personal data; redact by key name.
4. Log decisions and outcomes, not every variable.

## Code

`logging_setup.py` configures structlog to write JSON with timestamp, level, bound context (via `structlog.contextvars`) and a processor that redacts keys such as `password`, `api_key` and `authorization`. `configure(stream)` accepts a stream so tests can capture and parse the output.

## Exercises

1. Add a `service` field to every event.
2. Redact email addresses found inside message strings.

## Run it

```bash
cd course/03-code-quality
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 09-structured-logging
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- logging module (Python 2.3, 2003), structlog (2013)
