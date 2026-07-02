import numpy as np
import pytest
import torch

from sd_components import TINY, describe, encode_prompt, manual_generate


def cached() -> bool:
    from huggingface_hub import try_to_load_from_cache

    return isinstance(try_to_load_from_cache(TINY, "model_index.json"), str)


pytestmark = pytest.mark.skipif(not cached(), reason="tiny SD pipeline not in local HF cache")


@pytest.fixture(scope="module")
def pipe():  # type: ignore[no-untyped-def]
    from sd_components import load

    return load()


def test_components(pipe) -> None:  # type: ignore[no-untyped-def]
    d = describe(pipe)
    assert d["latent_channels"] == 4
    assert d["unet"] > d["vae"] > 0
    emb = encode_prompt(pipe, "a red bicycle")
    assert emb.shape[:2] == (1, pipe.tokenizer.model_max_length)


def test_vae_round_trip_shapes(pipe) -> None:  # type: ignore[no-untyped-def]
    img = torch.rand(1, 3, 64, 64) * 2 - 1
    with torch.no_grad():
        lat = pipe.vae.encode(img).latent_dist.mean
        out = pipe.vae.decode(lat).sample
    f = pipe.vae_scale_factor
    assert lat.shape == (1, 4, 64 // f, 64 // f)
    assert out.shape == img.shape


def test_manual_loop_matches_pipeline(pipe) -> None:  # type: ignore[no-untyped-def]
    mine = manual_generate(pipe, "a cat", steps=4, seed=0).permute(0, 2, 3, 1).numpy()
    ref = pipe(
        "a cat",
        num_inference_steps=4,
        guidance_scale=7.5,
        height=64,
        width=64,
        generator=torch.Generator().manual_seed(0),
        output_type="np",
    ).images
    np.testing.assert_allclose(mine, ref, atol=1e-3)
