# Containerising with Docker

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 16 of 18

**Goal.** Multi-stage builds, non-root users, pinned bases, health checks; static Dockerfile lint.

## Images you can trust in production

Docker (released March 2013) packages a service with its runtime. **Multi-stage builds** (Docker 17.05, May 2017) let one stage install build tools and dependencies and a final, slim stage copy only what is needed to run.

A checklist for Python service images:

| Practice | Why |
|---|---|
| Pin the base image to a version (`python:3.12.11-slim-bookworm`), ideally also by digest | `latest` changes under you; builds become unreproducible |
| Multi-stage: build a virtualenv in one stage, copy it into the runtime stage | No compilers or caches in the final image; smaller attack surface |
| Copy `requirements.txt` and install **before** copying code | Dependency layers stay cached when only code changes |
| `pip install --no-cache-dir` and `apt-get install --no-install-recommends` + clean lists | Smaller images |
| Run as a **non-root** `USER` | Limits damage if the process is compromised |
| `HEALTHCHECK` (or platform probes) | Orchestrators know when the service is ready |
| `COPY`, not `ADD`, for local files | `ADD` also fetches URLs and unpacks archives: surprising behaviour |
| A `.dockerignore` | Keeps `.venv`, `.git`, caches and secrets out of the build context |
| Exec-form `CMD ["uvicorn", ...]` | Signals reach the process, so shutdown is graceful |

**This box has no Docker engine**, so the images in this lesson are **linted statically, not built**. Build them on your machine from the module folder: `docker build -f 16-dockerfile-best-practices/Dockerfile.tickets -t tickets .`.

## Code

`Dockerfile.tickets`, `Dockerfile.triage` and `Dockerfile.gateway` follow the checklist (build context: `course/17-microservices`). `lint_dockerfiles.py` parses Dockerfiles (including line continuations) and checks the rules above. Tests lint both real files and a deliberately bad Dockerfile that breaks every rule.

## Exercises

1. Add a lint rule that flags `COPY . .` (copying the whole build context).
2. If you have Docker locally, compare image sizes with and without the multi-stage build.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 16-dockerfile-best-practices
python lint_dockerfiles.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Docker (Mar 2013), multi-stage builds (May 2017)
- Care: Images are linted here, not built; build them on a machine with Docker.
