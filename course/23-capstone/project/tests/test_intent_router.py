import json
from pathlib import Path

import torch

from support_platform.intent_router import LABELLED, IntentRouter, hash_tokenize, keyword_route
from train.train_router_lora import accuracy, build_model, load_adapter, main, split, train


def test_keyword_baseline() -> None:
    acc = sum(keyword_route(t) == lbl for t, lbl in LABELLED) / len(LABELLED)
    assert acc >= 0.8
    assert keyword_route("Tell me a joke") == "other"
    assert hash_tokenize(["a b"])["attention_mask"].sum() == 2


def test_lora_trains_and_round_trips(tmp_path: Path) -> None:
    model = build_model()
    trainable, total = model.get_nb_trainable_parameters()
    assert trainable / total < 0.1  # LoRA + head only
    train_set, test_set = split()
    losses = train(model, train_set, epochs=40)
    assert losses[-1] < losses[0] * 0.5
    assert accuracy(model, train_set) >= 0.9
    model.save_pretrained(str(tmp_path))
    restored = load_adapter(tmp_path)
    batch = hash_tokenize([t for t, _ in test_set])
    model.eval()
    restored.eval()
    with torch.no_grad():
        assert torch.allclose(model(**batch).logits, restored(**batch).logits, atol=1e-5)


def test_router_falls_back_to_keywords() -> None:
    assert IntentRouter().route("my parcel is late") == ("shipping", "keywords")
    unsure = IntentRouter(
        build_model(), min_confidence=0.99
    )  # untrained model is never that confident
    assert unsure.route("my parcel is late") == ("shipping", "keywords")


def test_dry_run_cli(tmp_path: Path) -> None:
    assert main(["--dry-run", "--out", str(tmp_path / "adapter")]) == 0
    report = json.loads((tmp_path / "adapter" / "report.json").read_text())
    assert report["trainable_params"] < report["total_params"]
    assert (tmp_path / "adapter" / "adapter_config.json").exists()
