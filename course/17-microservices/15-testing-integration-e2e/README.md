# Testing III: integration and end-to-end

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 15 of 18

**Goal.** Start services as local processes and run end-to-end scenarios with scripted fakes.

## The whole platform, for real

End-to-end tests start the actual services as separate processes, talking over real HTTP on localhost, and run a user scenario through the gateway. They catch what in-process tests cannot: wrong environment variables, ports, startup ordering, serialisation across the wire.

Keep them **few and focused on journeys**: "a customer opens a ticket, it gets triaged, an agent resolves it". Make them deterministic by using **scripted fakes** for anything external (the triage service runs with its keyword fake LLM), and make them robust: wait for `/healthz` instead of sleeping, use free ports, always stop processes (even on failure) and collect their logs for debugging.

On a developer machine this is the native fallback to Docker Compose (lessons 16–17): the same services and environment variables, just as local processes.

## Code

`e2e_runner.py` provides a `Platform` context manager that picks free ports, starts tickets, triage and gateway with `uvicorn --factory` (pointing `--app-dir` at the lesson folders), passes service URLs through environment variables, waits for health and tears everything down, printing logs if something fails. `test_e2e.py` runs the support journey and a failure scenario (triage stopped: the gateway answers 502 and the ticket stays open).

## Exercises

1. Add a scenario that lists tickets by status through the gateway after several triages.
2. Capture and assert that the same `X-Request-ID` appears in every service's log for one request.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 15-testing-integration-e2e
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Practice
