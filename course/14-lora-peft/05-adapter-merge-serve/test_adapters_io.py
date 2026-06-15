import json
from pathlib import Path

import torch

from adapters_io import load_with_both, logits, save_both, tensor_names, tiny_llama

IDS = torch.randint(0, 256, (1, 8), generator=torch.Generator().manual_seed(0))


def test_saved_files_contain_only_lora(tmp_path: Path) -> None:
    paths = save_both(tmp_path)
    cfg = json.loads((paths["support"] / "adapter_config.json").read_text())
    assert cfg["r"] == 4 and sorted(cfg["target_modules"]) == ["q_proj", "v_proj"]
    names = tensor_names(paths["support"])
    assert names and all("lora_" in n for n in names)
    assert len(names) == 2 * 2 * 2  # layers x modules x (A, B)
    assert tensor_names(paths["legal"]) == names


def test_switching_and_merging(tmp_path: Path) -> None:
    model = load_with_both(save_both(tmp_path))
    base_out = logits(tiny_llama(), IDS)
    model.set_adapter("support")
    support = logits(model, IDS)
    model.set_adapter("legal")
    legal = logits(model, IDS)
    assert not torch.allclose(support, base_out)
    assert not torch.allclose(support, legal)
    model.set_adapter("support")
    merged = model.merge_and_unload(adapter_names=["support"])
    torch.testing.assert_close(logits(merged, IDS), support, rtol=1e-4, atol=1e-4)
