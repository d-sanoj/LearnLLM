"""Tool definitions with Pydantic, JSON Schema export and a validating registry."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal

import jsonschema
from pydantic import BaseModel, Field, ValidationError


@dataclass
class ToolResult:
    ok: bool
    content: str


@dataclass
class Tool:
    name: str
    description: str
    args_model: type[BaseModel]
    fn: Callable[[Any], Any]

    def schema(self) -> dict[str, Any]:
        s = self.args_model.model_json_schema()
        s.pop("title", None)
        return s

    def spec(self) -> dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.schema(),
            },
        }


class Registry:
    def __init__(self) -> None:
        self.tools: dict[str, Tool] = {}

    def tool(
        self, name: str, description: str, args: type[BaseModel]
    ) -> Callable[[Callable[[Any], Any]], Callable[[Any], Any]]:
        def deco(fn: Callable[[Any], Any]) -> Callable[[Any], Any]:
            if name in self.tools:
                raise ValueError(f"duplicate tool {name}")
            self.tools[name] = Tool(name, description, args, fn)
            return fn

        return deco

    def specs(self) -> list[dict[str, Any]]:
        return [t.spec() for t in self.tools.values()]

    def execute(self, name: str, raw_args: str) -> ToolResult:
        tool = self.tools.get(name)
        if tool is None:
            return ToolResult(False, f"unknown tool '{name}'. Available: {sorted(self.tools)}")
        try:
            data = json.loads(raw_args or "{}")
            jsonschema.validate(data, tool.schema())
            args = tool.args_model.model_validate(data)
        except json.JSONDecodeError as e:
            return ToolResult(False, f"arguments are not valid JSON: {e.msg}")
        except jsonschema.ValidationError as e:
            return ToolResult(False, f"invalid arguments: {e.message}")
        except ValidationError as e:
            return ToolResult(False, f"invalid arguments: {e.errors()[0]['msg']}")
        result = tool.fn(args)
        return ToolResult(True, result if isinstance(result, str) else json.dumps(result))


registry = Registry()


class ConvertArgs(BaseModel):
    amount: float = Field(gt=0, description="Amount to convert")
    currency: Literal["USD", "GBP", "JPY"] = Field(description="Target currency")


RATES = {"USD": 1.08, "GBP": 0.85, "JPY": 162.0}


@registry.tool("convert_eur", "Convert an amount in euros to another currency.", ConvertArgs)
def convert_eur(args: ConvertArgs) -> dict[str, float | str]:
    return {"amount": round(args.amount * RATES[args.currency], 2), "currency": args.currency}


class SearchArgs(BaseModel):
    query: str = Field(min_length=2)
    limit: int = Field(default=3, ge=1, le=10)


@registry.tool("search_docs", "Search internal docs. Use for company policy questions.", SearchArgs)
def search_docs(args: SearchArgs) -> list[str]:
    return [f"doc about {args.query} #{i}" for i in range(args.limit)]
