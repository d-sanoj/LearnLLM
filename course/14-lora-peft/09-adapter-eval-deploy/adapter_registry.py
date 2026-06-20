"""An adapter registry with eval-gated promotion, compatibility checks and rollback."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

STAGES = ["candidate", "staging", "production"]


class PromotionBlocked(Exception):
    pass


class Incompatible(Exception):
    pass


@dataclass
class AdapterVersion:
    name: str
    version: str
    base_model: str
    base_revision: str
    sha256: str
    scores: dict[str, float]
    stage: str = "candidate"


@dataclass
class Gates:
    min_target: float = 0.8
    max_probe_drop: float = 0.02


@dataclass
class Registry:
    gates: Gates = field(default_factory=Gates)
    versions: dict[tuple[str, str], AdapterVersion] = field(default_factory=dict)
    production: dict[str, list[str]] = field(default_factory=dict)

    def register(
        self,
        name: str,
        version: str,
        base_model: str,
        base_revision: str,
        weights: Path,
        scores: dict[str, float],
    ) -> AdapterVersion:
        digest = hashlib.sha256(weights.read_bytes()).hexdigest()
        v = AdapterVersion(name, version, base_model, base_revision, digest, scores)
        self.versions[(name, version)] = v
        return v

    def promote(self, name: str, version: str) -> str:
        v = self.versions[(name, version)]
        failures = []
        if v.scores.get("target", 0.0) < self.gates.min_target:
            failures.append(f"target {v.scores.get('target', 0.0):.2f} < {self.gates.min_target}")
        failures += [
            f"{k} dropped {-s:.2f}"
            for k, s in v.scores.items()
            if k.startswith("probe_") and s < -self.gates.max_probe_drop
        ]
        if failures:
            raise PromotionBlocked("; ".join(failures))
        v.stage = STAGES[min(STAGES.index(v.stage) + 1, len(STAGES) - 1)]
        if v.stage == "production":
            self.production.setdefault(name, []).append(version)
        return v.stage

    def current(self, name: str) -> AdapterVersion:
        return self.versions[(name, self.production[name][-1])]

    def rollback(self, name: str) -> AdapterVersion:
        history = self.production[name]
        if len(history) < 2:
            raise ValueError("nothing to roll back to")
        history.pop()
        return self.current(name)

    def check_compatible(self, name: str, base_model: str, base_revision: str) -> None:
        v = self.current(name)
        if (v.base_model, v.base_revision) != (base_model, base_revision):
            raise Incompatible(f"{name} {v.version} needs {v.base_model}@{v.base_revision}")
