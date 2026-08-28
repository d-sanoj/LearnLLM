"""Lint Mermaid flowcharts written with C4 conventions."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

NODE = re.compile(r'^\s*(\w+)\s*(?:\[\(|\(\[|\[|\()"([^"]+)"')
EDGE = re.compile(r"^\s*(\w+)\s*-->\s*(\|\"?([^|\"]*)\"?\|)?\s*(\w+)")
TYPE = re.compile(
    r"\[(Person|Software System|External System|Container(?::[^\]]+)?|Database(?::[^\]]+)?)\]"
)


@dataclass
class Diagram:
    nodes: dict[str, str] = field(default_factory=dict)  # id -> label
    edges: list[tuple[str, str, str]] = field(default_factory=list)  # src, dst, label
    subgraphs: dict[str, set[str]] = field(default_factory=dict)


def parse(text: str) -> Diagram:
    d = Diagram()
    current: str | None = None
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("subgraph"):
            current = stripped.split()[1].split("[")[0]
            d.subgraphs[current] = set()
            continue
        if stripped == "end":
            current = None
            continue
        if m := EDGE.match(line):
            d.edges.append((m.group(1), m.group(4), (m.group(3) or "").strip()))
        elif m := NODE.match(line):
            d.nodes[m.group(1)] = m.group(2)
            if current:
                d.subgraphs[current].add(m.group(1))
    return d


def c4_type(label: str) -> str | None:
    m = TYPE.search(label)
    return m.group(1).split(":")[0] if m else None


def lint(d: Diagram) -> list[str]:
    errors: list[str] = []
    for node, label in d.nodes.items():
        if c4_type(label) is None:
            errors.append(f"{node}: label must declare a C4 type")
    used = set()
    for src, dst, label in d.edges:
        used |= {src, dst}
        if not label:
            errors.append(f"{src} --> {dst}: edge needs a label")
        for n in (src, dst):
            if n not in d.nodes and n not in d.subgraphs:
                errors.append(f"{src} --> {dst}: unknown node {n}")
    for node in d.nodes:
        if node not in used:
            errors.append(f"{node}: orphan node")
    inside = set().union(*d.subgraphs.values()) if d.subgraphs else set()
    for node, label in d.nodes.items():
        if c4_type(label) in {"Container", "Database"} and node not in inside:
            errors.append(f"{node}: container outside the system boundary")
    return errors


def cross_check(context: Diagram, containers: Diagram) -> list[str]:
    ctx_ext = {
        n for n, lab in context.nodes.items() if c4_type(lab) in {"Person", "External System"}
    }
    con_ext = {
        n for n, lab in containers.nodes.items() if c4_type(lab) in {"Person", "External System"}
    }
    return [
        f"{n}: in container diagram but missing from context" for n in sorted(con_ext - ctx_ext)
    ]


def load(path: str | Path) -> Diagram:
    return parse(Path(path).read_text())
