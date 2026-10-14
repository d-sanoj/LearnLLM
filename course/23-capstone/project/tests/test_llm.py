import pytest

from support_platform.llm import (
    IDK,
    Budget,
    BudgetExceeded,
    FakeLLM,
    LLMClient,
    TransientLLMError,
    extractive_answer,
)

PROMPT = """Sources:
[1] Refunds > Refund timing :: Refunds are issued within 5 business days. Banks can add 2-3 days.
[2] Shipping > Delivery times :: Standard delivery takes 3-5 business days.

Question: How many business days do refunds take?"""


def msgs(text: str = PROMPT) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": "Answer from sources."},
        {"role": "user", "content": text},
    ]


def test_extractive_fake() -> None:
    assert extractive_answer(PROMPT) == "Refunds are issued within 5 business days. [1]"
    assert (
        extractive_answer(
            "Sources:\n[1] A > B :: Cats sleep a lot.\n\nQuestion: quantum chromodynamics?"
        )
        == IDK
    )


def test_retries_then_fallback() -> None:
    flaky = FakeLLM(name="primary", fail_times=2)
    client = LLMClient([flaky], backoff=0)
    assert client.complete("acme", msgs()).provider == "primary" and flaky.calls == 3
    dead, backup = FakeLLM(name="primary", fail_times=99), FakeLLM(name="backup")
    result = LLMClient([dead, backup], backoff=0).complete("acme", msgs())
    assert (result.provider, dead.calls) == ("backup", 3)
    with pytest.raises(TransientLLMError):
        LLMClient([FakeLLM(fail_times=99)], backoff=0).complete("acme", msgs())


def test_cache_and_budget() -> None:
    fake = FakeLLM(price_key="large")
    client = LLMClient([fake], budget=Budget(daily_usd=0.0005), backoff=0)
    first = client.complete("acme", msgs())
    second = client.complete("acme", msgs())
    assert not first.cached and second.cached and fake.calls == 1
    assert first.cost_usd > 0 and second.cost_usd == 0
    client.complete("acme", msgs(PROMPT + " Please."), temperature=0.7)
    with pytest.raises(BudgetExceeded):
        client.complete("acme", msgs(PROMPT + " Thanks."))
    assert client.complete("globex", msgs()).text  # budgets are per tenant


def test_streaming_records_usage() -> None:
    client = LLMClient([FakeLLM(fail_times=1)], backoff=0)
    pieces = list(client.stream("acme", msgs()))
    assert "".join(pieces) == "Refunds are issued within 5 business days. [1]" and len(pieces) > 3
    assert client.usage[-1][1].completion_tokens > 0
