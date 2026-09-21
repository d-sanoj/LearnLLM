import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import torch
from fastapi.testclient import TestClient

from export_onnx import TinyClassifier, encode, export
from serve_onnx import Predictor, create_app
from serve_onnx import encode as serve_encode


@pytest.fixture(scope="module")
def exported(tmp_path_factory: pytest.TempPathFactory) -> tuple[TinyClassifier, Path]:
    torch.manual_seed(0)
    model = TinyClassifier()
    path = export(model, tmp_path_factory.mktemp("onnx") / "clf.onnx")
    return model, path


@pytest.mark.parametrize("batch", [1, 4, 33])
def test_outputs_match(exported: tuple[TinyClassifier, Path], batch: int) -> None:
    model, path = exported
    texts = [f"ticket {i} about refund and login error" * (i % 3 + 1) for i in range(batch)]
    with torch.no_grad():
        ref = model(torch.from_numpy(encode(texts))).numpy()
    got = Predictor(path).logits(texts)
    np.testing.assert_allclose(got, ref, atol=1e-5)


def test_encoders_agree_and_api(exported: tuple[TinyClassifier, Path]) -> None:
    np.testing.assert_array_equal(encode(["A b c"]), serve_encode(["A b c"]))
    client = TestClient(create_app(Predictor(exported[1])))
    r = client.post("/predict", json={"texts": ["charged twice", "app crashes"]})
    assert r.status_code == 200 and len(r.json()["labels"]) == 2


def test_server_does_not_import_torch() -> None:
    code = "import sys, serve_onnx; print('torch' in sys.modules)"
    out = subprocess.run(
        [sys.executable, "-c", code],
        cwd=Path(__file__).parent,
        capture_output=True,
        text=True,
        check=True,
    )
    assert out.stdout.strip() == "False"
