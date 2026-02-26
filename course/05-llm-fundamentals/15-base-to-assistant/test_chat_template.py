import pytest
from transformers import AutoTokenizer

from chat_template import render_chatml, render_llama2, render_zephyr

CONVO = [
    {"role": "system", "content": "You are a concise IT support assistant."},
    {"role": "user", "content": "My VPN will not connect."},
    {"role": "assistant", "content": "Are you on the office Wi-Fi or at home?"},
    {"role": "user", "content": "At home."},
]


def test_chatml_matches_smollm2_instruct_template():
    tok = AutoTokenizer.from_pretrained("HuggingFaceTB/SmolLM2-135M-Instruct")
    official = tok.apply_chat_template(CONVO, tokenize=False, add_generation_prompt=True)
    assert render_chatml(CONVO, add_generation_prompt=True) == official


def test_llama2_folds_system_into_first_turn():
    text = render_llama2(CONVO)
    assert text.startswith(
        "<s>[INST] <<SYS>>\nYou are a concise IT support assistant.\n<</SYS>>\n\nMy VPN"
    )
    assert text.count("[INST]") == 2 and text.endswith("At home. [/INST]")


def test_zephyr_format():
    text = render_zephyr(CONVO[1:2], add_generation_prompt=True)
    assert text == "<|user|>\nMy VPN will not connect.</s>\n<|assistant|>\n"


def test_validation():
    with pytest.raises(ValueError):
        render_chatml([])
    with pytest.raises(ValueError):
        render_chatml([{"role": "robot", "content": "x"}])
