"""Render chats with the tokenizer's template and mask non-assistant tokens."""

from __future__ import annotations

from typing import Any, Protocol

IGNORE = -100
MODEL = "HuggingFaceTB/SmolLM2-135M-Instruct"
Message = dict[str, str]


class ChatTokenizer(Protocol):
    def apply_chat_template(self, conversation: list[Message], **kwargs: Any) -> Any: ...
    def __call__(self, text: str, **kwargs: Any) -> Any: ...


def encode(tok: ChatTokenizer, text: str) -> list[int]:
    return list(tok(text, add_special_tokens=False)["input_ids"])


def render(tok: ChatTokenizer, messages: list[Message], generation_prompt: bool = False) -> str:
    return str(
        tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=generation_prompt)
    )


def build_example(tok: ChatTokenizer, messages: list[Message]) -> dict[str, list[int]]:
    """Return input_ids and labels where only assistant tokens are trained on."""
    input_ids = encode(tok, render(tok, messages))
    labels = [IGNORE] * len(input_ids)
    for i, msg in enumerate(messages):
        if msg["role"] != "assistant":
            continue
        prefix = encode(tok, render(tok, messages[:i], generation_prompt=True))
        upto = encode(tok, render(tok, messages[: i + 1]))
        if input_ids[: len(prefix)] != prefix or input_ids[: len(upto)] != upto:
            raise ValueError("chat template is not prefix-stable; cannot locate assistant span")
        labels[len(prefix) : len(upto)] = input_ids[len(prefix) : len(upto)]
    return {"input_ids": input_ids, "labels": labels}


class CharChatTokenizer:
    """Tiny ChatML-style tokenizer: one token per character. For tests and demos."""

    def apply_chat_template(self, conversation: list[Message], **kwargs: Any) -> str:
        text = "".join(f"<{m['role']}>{m['content']}</s>\n" for m in conversation)
        return text + ("<assistant>" if kwargs.get("add_generation_prompt") else "")

    def __call__(self, text: str, **kwargs: Any) -> dict[str, list[int]]:
        return {"input_ids": [ord(c) for c in text]}

    def decode(self, ids: list[int]) -> str:
        return "".join(chr(i) for i in ids)
