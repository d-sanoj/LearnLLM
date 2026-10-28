import ast
import time
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient

from support_platform.app import build_container, create_app
from support_platform.limits import TokenBucket

LOCUSTFILE = Path(__file__).resolve().parents[1] / "perf" / "locustfile.py"


def test_locustfile_targets_real_routes() -> None:
    tree = ast.parse(LOCUSTFILE.read_text())
    paths = {
        n.value
        for n in ast.walk(tree)
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value.startswith("/")
    }
    tasks = [
        f
        for f in ast.walk(tree)
        if isinstance(f, ast.FunctionDef)
        and any(
            isinstance(d, ast.Call) and getattr(d.func, "id", "") == "task"
            for d in f.decorator_list
        )
    ]
    app_paths = set(
        create_app().openapi()["paths"]
    )  # included routers are not flattened into app.routes
    assert paths and paths <= app_paths
    assert len(tasks) == 4


def test_smoke_load() -> None:
    container = build_container()
    client = TestClient(
        create_app(container, limiter=TokenBucket(rate_per_minute=1e6, burst=10_000))
    )
    headers = {"Authorization": f"Bearer {container.provider.issue('load', 'acme', 'customer')}"}
    questions = [
        "How do I reset my password?",
        "What does error E-1042 mean?",
        "How long do refunds take?",
        "Where is my parcel?",
        "How much is the Pro plan?",
    ]
    latencies = []
    for i in range(200):
        start = time.perf_counter()
        r = client.post("/ask", json={"question": questions[i % len(questions)]}, headers=headers)
        latencies.append(time.perf_counter() - start)
        assert r.status_code == 200
    p50, p95 = np.percentile(latencies, [50, 95])
    assert p95 < 0.5, f"p95 {p95:.3f}s"  # generous: catches gross regressions, not a benchmark
    assert p50 <= p95
    assert len(container.llm.usage) <= len(questions)  # repeats served by the semantic cache
