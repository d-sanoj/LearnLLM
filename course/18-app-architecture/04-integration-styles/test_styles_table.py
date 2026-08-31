import pytest

from styles_table import STYLES, Interaction, choose


@pytest.mark.parametrize(
    ("interaction", "style"),
    [
        (Interaction("browser"), "rest"),
        (Interaction("browser", streaming=True), "sse"),
        (Interaction("internal_service", streaming=True), "grpc"),
        (Interaction("browser", many_resources_per_screen=True), "graphql"),
        (Interaction("internal_service", needs_answer_now=False, fan_out=True), "event_stream"),
        (Interaction("third_party", needs_answer_now=False), "webhook"),
        (Interaction("internal_service"), "rest"),
    ],
)
def test_choose(interaction: Interaction, style: str) -> None:
    chosen, reason = choose(interaction)
    assert chosen == style and chosen in STYLES and reason


def test_fan_out_reason() -> None:
    assert (
        "fan-out"
        in choose(Interaction("internal_service", needs_answer_now=False, fan_out=True))[1]
    )
