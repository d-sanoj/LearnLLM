import base64
import io
import time

from fastapi.testclient import TestClient
from PIL import Image, PngImagePlugin

from imagesvc.app import create_app
from imagesvc.jobs import safety_check


def fake_generate(prompt: str, seed: int, steps: int, size: int) -> Image.Image:
    if prompt == "explode":
        raise RuntimeError("generator crashed")
    return Image.new("RGB", (size // 8, size // 8), (seed % 256, 100, 200))


def wait(client: TestClient, job_id: str, timeout: float = 5.0) -> dict:
    end = time.time() + timeout
    while time.time() < end:
        body = client.get(f"/jobs/{job_id}").json()
        if body["status"] in {"done", "failed", "rejected"}:
            return body
        time.sleep(0.02)
    raise AssertionError("job did not finish")


def test_job_lifecycle_and_provenance() -> None:
    with TestClient(create_app(fake_generate, model="fake-v1")) as client:
        r = client.post("/jobs", json={"prompt": "a lighthouse at dusk", "seed": 7, "size": 512})
        assert r.status_code == 202
        body = wait(client, r.json()["id"])
        assert body["status"] == "done"
        img = Image.open(io.BytesIO(base64.b64decode(body["png_base64"])))
        assert isinstance(img, PngImagePlugin.PngImageFile)
        assert img.size == (64, 64)
        assert img.text["ai_generated"] == "true"
        assert img.text["model"] == "fake-v1" and img.text["seed"] == "7"


def test_safety_and_validation() -> None:
    assert safety_check("a cat") is None
    with TestClient(create_app(fake_generate)) as client:
        r = client.post("/jobs", json={"prompt": "GORE scene"})
        assert r.json()["status"] == "rejected"
        assert client.post("/jobs", json={"prompt": "x", "steps": 500}).status_code == 422
        assert client.post("/jobs", json={"prompt": "x", "size": 100}).status_code == 422
        assert client.get("/jobs/nope").status_code == 404


def test_generator_failure_is_reported() -> None:
    with TestClient(create_app(fake_generate)) as client:
        job_id = client.post("/jobs", json={"prompt": "explode"}).json()["id"]
        body = wait(client, job_id)
        assert body["status"] == "failed" and "crashed" in body["error"]
