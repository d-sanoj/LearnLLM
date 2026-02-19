import math

import pytest
import torch

from tiny_gpt import CharTokenizer
from train import DATA, load_checkpoint, save_checkpoint, train

SMALL = {"context": 32, "d_model": 48, "n_heads": 4, "n_layers": 2}


@pytest.fixture(scope="module")
def trained():
    return train(DATA.read_text(), SMALL, steps=150, batch_size=16, seed=0)


def test_tokenizer_round_trip():
    tok = CharTokenizer("hello world")
    assert tok.decode(tok.encode("low word")) == "low word"


def test_loss_falls_well_below_uniform_baseline(trained):
    model, tok, hist = trained
    baseline = math.log(tok.vocab_size)
    assert hist["train"][0] == pytest.approx(baseline, abs=1.0)
    assert sum(hist["train"][-10:]) / 10 < baseline - 1.0
    assert min(hist["val"]) < hist["val"][0]
    assert hist["best_step"][0] > 0


def test_checkpoint_round_trip(tmp_path, trained):
    model, tok, _ = trained
    path = tmp_path / "ckpt.pt"
    save_checkpoint(path, model, tok)
    loaded, tok2 = load_checkpoint(path)
    idx = torch.tensor([tok.encode("The printer")])
    model.eval()
    with torch.no_grad():
        assert torch.allclose(model(idx)[0], loaded(idx)[0])
    assert tok2.chars == tok.chars


def test_generation_is_seeded(trained):
    model, tok, _ = trained
    start = torch.tensor([tok.encode("The ")])
    a = model.generate(start, 30, seed=1)
    assert torch.equal(a, model.generate(start, 30, seed=1))
    assert a.shape == (1, 34)
    assert set(tok.decode(a[0].tolist())) <= set(tok.chars)
