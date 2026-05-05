import json

import pytest
from pydantic import BaseModel

from tools import Registry, registry


def test_spec_export() -> None:
    specs = {s["function"]["name"]: s for s in registry.specs()}
    params = specs["convert_eur"]["function"]["parameters"]
    assert params["required"] == ["amount", "currency"]
    assert params["properties"]["currency"]["enum"] == ["USD", "GBP", "JPY"]
    assert specs["search_docs"]["function"]["parameters"]["properties"]["limit"]["maximum"] == 10


def test_valid_call() -> None:
    r = registry.execute("convert_eur", '{"amount": 10, "currency": "USD"}')
    assert r.ok
    assert json.loads(r.content) == {"amount": 10.8, "currency": "USD"}


@pytest.mark.parametrize(
    ("name", "args", "fragment"),
    [
        ("convert_eur", "{not json", "not valid JSON"),
        ("convert_eur", '{"amount": 10, "currency": "CHF"}', "invalid arguments"),
        ("convert_eur", '{"amount": -1, "currency": "USD"}', "invalid arguments"),
        ("search_docs", '{"query": "x"}', "invalid arguments"),
        ("delete_db", "{}", "unknown tool"),
    ],
)
def test_errors_are_results_not_exceptions(name: str, args: str, fragment: str) -> None:
    r = registry.execute(name, args)
    assert not r.ok
    assert fragment in r.content


def test_duplicate_names_rejected() -> None:
    reg = Registry()

    class A(BaseModel):
        x: int

    reg.tool("t", "d", A)(lambda a: a.x)
    with pytest.raises(ValueError):
        reg.tool("t", "d", A)(lambda a: a.x)
