from fastapi.testclient import TestClient

from support_platform.app import build_container, create_app
from support_platform.jobs import JobQueue, TransientJobError
from support_platform.limits import SemanticCache, TokenBucket
from support_platform.retrieval import HashingEmbedder


class Clock:
    def __init__(self) -> None:
        self.t = 0.0

    def __call__(self) -> float:
        return self.t


def test_token_bucket() -> None:
    clock = Clock()
    bucket = TokenBucket(rate_per_minute=60, burst=3, clock=clock)
    assert [bucket.allow("acme")[0] for _ in range(4)] == [True, True, True, False]
    assert bucket.allow("globex")[0]  # separate bucket per tenant
    allowed, retry = bucket.allow("acme")
    assert not allowed and 0 < retry <= 1
    clock.t += 1.0
    assert bucket.allow("acme")[0]


def test_semantic_cache() -> None:
    clock = Clock()
    cache = SemanticCache(HashingEmbedder(), ttl=60, clock=clock)
    cache.put("acme", "How do I reset my password?", "answer-1")
    assert cache.get("acme", "how do i reset my password") == "answer-1"
    assert cache.get("acme", "How do I cancel my subscription?") is None
    assert cache.get("globex", "How do I reset my password?") is None
    clock.t += 61
    assert cache.get("acme", "How do I reset my password?") is None


def test_rate_limit_middleware_and_cache_in_app() -> None:
    container = build_container()
    client = TestClient(create_app(container, limiter=TokenBucket(rate_per_minute=1, burst=2)))
    headers = {"Authorization": f"Bearer {container.provider.issue('u', 'acme', 'customer')}"}
    codes = [
        client.post(
            "/ask", json={"question": "How do I reset my password?"}, headers=headers
        ).status_code
        for _ in range(3)
    ]
    assert codes == [200, 200, 429]
    r = client.post("/ask", json={"question": "again?"}, headers=headers)
    assert int(r.headers["Retry-After"]) >= 1
    assert (
        len(container.llm.usage) == 1
    )  # the second identical question was served from the semantic cache
    assert client.get("/healthz").status_code == 200  # not rate limited


def test_job_queue() -> None:
    queue, calls = JobQueue(max_attempts=3), {"flaky": 0}

    def flaky(source: str) -> str:
        calls["flaky"] += 1
        if calls["flaky"] < 3:
            raise TransientJobError("index busy")
        return source

    def broken(source: str) -> str:
        raise ValueError("unparseable document")

    a = queue.enqueue("flaky", {"source": "a.md"}, key="ingest:a.md:v1")
    assert queue.enqueue("flaky", {"source": "a.md"}, key="ingest:a.md:v1") is a
    queue.enqueue("broken", {"source": "b.md"}, key="ingest:b.md:v1")
    counts = queue.run_pending({"flaky": flaky, "broken": broken})
    assert counts == {"done": 1, "retried": 2, "dead": 1}
    assert a.result == "a.md" and a.attempts == 3
    assert [j.payload["source"] for j in queue.dead_letter] == ["b.md"]
    assert "ValueError" in queue.dead_letter[0].error
