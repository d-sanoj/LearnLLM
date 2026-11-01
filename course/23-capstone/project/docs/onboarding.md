# Onboarding

## 1. Set up (10 minutes)
```bash
git clone https://github.com/d-sanoj/LearnLLM.git
cd LearnLLM/course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]' --extra-index-url https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match
make check
```
Everything runs offline with the hashing embedder and `FakeLLM`. Real models are opt-in.

## 2. Run it (5 minutes)
```bash
SP_ENV=dev uvicorn support_platform.app:create_app --factory --reload
```
Open `http://localhost:8000/login?role=customer`, then ask a question. The API reference is at `/docs`.

## 3. Map of the code
| Path | What lives there |
|---|---|
| `src/support_platform/app.py` | Composition root: wiring of every component |
| `auth.py` | Mini identity provider, token verification, scopes |
| `domain.py`, `db.py`, `migrations/` | Entities, repository, schema migrations |
| `ingest.py`, `retrieval.py` | Knowledge in, knowledge out |
| `llm.py` | Gateway: providers, retries, cache, budgets |
| `api/qa.py`, `api/agent.py` | HTTP endpoints |
| `agent.py`, `tools.py` | Tool-using assistant with approvals |
| `telemetry.py`, `limits.py`, `jobs.py`, `security.py` | Cross-cutting concerns |
| `web/` | Server-rendered pages |
| `evals/`, `perf/`, `docker/`, `k8s/`, `docs/` | Quality gate, load tests, deployment, documentation |

## 4. How a question flows
See `docs/architecture.md`, "Request flow for /ask". Read `tests/test_qa_api.py` next: tests are the executable spec.

## 5. Making a change
1. Branch from `main`; keep pull requests small.
2. Write or update a test first; run `make check`.
3. If you change behaviour visible to users, add a line under `Unreleased` in `CHANGELOG.md`.
4. If you make a decision others will ask about, add an ADR in `docs/adr/`.
5. If you change prompts or retrieval, run `python evals/run_evals.py` and include the numbers in the PR.
