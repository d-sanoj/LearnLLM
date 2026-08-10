# Configuration, discovery and 12-factor

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 12 of 18

**Goal.** Env-driven config, static and registry-based discovery, health checks.

## Configuration and finding each other

The **Twelve-Factor App** (Heroku engineers, 2011) set out practices for services that run anywhere. Two matter most here:

- **III. Config in the environment.** Anything that differs between deploys (URLs, credentials, feature flags) comes from environment variables, not from code or committed files. Validate config **at startup** and fail fast with a clear message; a typo should not surface at 3 a.m. as a `KeyError` on the first request.
- **XI. Logs as event streams** and **IX. Disposability** (fast start, graceful shutdown) also shape how services are run by Compose or Kubernetes.

**Service discovery** answers "where is the tickets service right now?":

| Approach | How | Example |
|---|---|---|
| Static config | URLs in environment variables | `TICKETS_URL=http://tickets:8000` in Compose |
| DNS | Platform DNS names resolve to healthy instances | Kubernetes Services, Compose service names |
| Registry | Instances register and heartbeat; clients query | Consul, Eureka |

**Health checks:** *liveness* ("is the process alive?", restart if not) and *readiness* ("can it serve traffic?", e.g. dependencies reachable) are different questions and should be different endpoints.

## Code

`config.py` loads and validates settings from an environment mapping (types, required keys, URL format, secrets never printed in `repr`). `discovery.py` has static discovery, a TTL-based registry with heartbeats and round-robin selection, and a readiness checker that probes dependencies over HTTP. Tests use explicit environment dicts, a fake clock and `httpx.MockTransport`.

## Exercises

1. Add a `LOG_LEVEL` setting restricted to standard level names.
2. Make the registry drop instances that fail two readiness checks in a row.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 12-config-discovery-12factor
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Twelve-Factor App (2011)
