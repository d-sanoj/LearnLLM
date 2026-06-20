import pytest
import torch

from peft_zoo import EXPECTED, trainable


@pytest.mark.parametrize("method", list(EXPECTED))
def test_trainable_counts_and_forward(method: str) -> None:
    count, model = trainable(method)
    assert count == EXPECTED[method]
    with torch.no_grad():
        out = model(torch.randint(0, 256, (1, 6))).logits
    assert out.shape[-1] == 256


def test_ordering() -> None:
    assert EXPECTED["ia3"] < EXPECTED["lora"] < EXPECTED["dora"]
