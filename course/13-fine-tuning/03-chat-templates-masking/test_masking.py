import pytest

from masking import IGNORE, MODEL, CharChatTokenizer, build_example

CHAT = [
    {"role": "user", "content": "Hi"},
    {"role": "assistant", "content": "Hello!"},
    {"role": "user", "content": "Bye"},
    {"role": "assistant", "content": "See you."},
]


def trained_text(tok: object, ex: dict[str, list[int]]) -> str:
    ids = [i for i, label in zip(ex["input_ids"], ex["labels"], strict=True) if label != IGNORE]
    return tok.decode(ids)  # type: ignore[attr-defined, no-any-return]


def test_only_assistant_tokens_are_trained() -> None:
    tok = CharChatTokenizer()
    ex = build_example(tok, CHAT)
    assert len(ex["input_ids"]) == len(ex["labels"])
    assert trained_text(tok, ex) == "Hello!</s>\nSee you.</s>\n"


def test_no_assistant_means_no_labels() -> None:
    ex = build_example(CharChatTokenizer(), CHAT[:1])
    assert set(ex["labels"]) == {IGNORE}


def real_tokenizer() -> object | None:
    try:
        from transformers import AutoTokenizer

        return AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    except Exception:
        return None


@pytest.mark.skipif(real_tokenizer() is None, reason="SmolLM2 tokenizer not in local HF cache")
def test_real_smollm2_template() -> None:
    tok = real_tokenizer()
    ex = build_example(tok, CHAT)  # type: ignore[arg-type]
    text = trained_text(tok, ex)
    assert "Hello!<|im_end|>" in text and "See you.<|im_end|>" in text
    assert "Hi" not in text.replace("Hello", "")
