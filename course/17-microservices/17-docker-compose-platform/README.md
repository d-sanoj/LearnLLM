# Docker Compose for the platform

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 17 of 18

**Goal.** Compose file for all services; schema validation and a native run script as fallback.

## Running the platform together

The **Compose Specification** (published as an open specification in April 2020) describes multi-container applications in one YAML file. `compose.yaml` runs the AI Support Platform: `redis`, `tickets`, `triage` and `gateway`.

Things the file gets right, and the validator checks:

- **Images built from the lesson 16 Dockerfiles** with the module folder as build context.
- **Only the gateway publishes a host port.** Internal services are reachable on the Compose network by service name (`http://tickets:8000`), which is DNS-based discovery (lesson 12).
- **Health-gated startup:** `depends_on` with `condition: service_healthy`, so the gateway waits for healthy dependencies instead of crash-looping.
- **Configuration through environment** (twelve-factor), with secrets taken from variables (`${API_TOKEN:?}`), never literal values in the file.
- **Restart policy** and **resource limits** for each service.
- **Named volumes** for state (`tickets-data`, `redis-data`).

**This box has no Docker engine**, so the Compose file is **validated statically** here. On your machine: `docker compose up --build` from this folder. The native fallback with the same services and environment variables is the end-to-end runner from lesson 15.

## Code

`validate_compose.py` loads the file and checks the rules above, plus that every `depends_on` target exists, there are no dependency cycles, and every service's environment points at service names that exist. Tests validate the real file and broken variants.

## Exercises

1. Add a `knowledge` service and make the validator pass.
2. Add a Compose profile `observability` with an OpenTelemetry collector.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 17-docker-compose-platform
python validate_compose.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Compose Specification (Apr 2020)
- Care: Compose files are validated statically in this repository.
