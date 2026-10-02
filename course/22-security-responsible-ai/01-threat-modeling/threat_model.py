"""STRIDE threat generation and OWASP LLM Top 10 (2025) mapping for the platform."""

from __future__ import annotations

from dataclasses import dataclass, field

STRIDE = {
    "S": "Spoofing",
    "T": "Tampering",
    "R": "Repudiation",
    "I": "Information disclosure",
    "D": "Denial of service",
    "E": "Elevation of privilege",
}
OWASP_LLM_2025 = {
    "LLM01": "Prompt Injection",
    "LLM02": "Sensitive Information Disclosure",
    "LLM03": "Supply Chain",
    "LLM04": "Data and Model Poisoning",
    "LLM05": "Improper Output Handling",
    "LLM06": "Excessive Agency",
    "LLM07": "System Prompt Leakage",
    "LLM08": "Vector and Embedding Weaknesses",
    "LLM09": "Misinformation",
    "LLM10": "Unbounded Consumption",
}


@dataclass(frozen=True)
class Flow:
    source: str
    target: str
    data: str
    crosses_boundary: bool
    kind: str = "api"  # api | prompt | retrieval | tool | model_output


@dataclass
class Threat:
    flow: Flow
    stride: str
    owasp: list[str]
    likelihood: int  # 1-3
    impact: int  # 1-3
    mitigations: list[str] = field(default_factory=list)

    @property
    def risk(self) -> int:
        return self.likelihood * self.impact

    @property
    def level(self) -> str:
        return "high" if self.risk >= 6 else "medium" if self.risk >= 3 else "low"


KIND_STRIDE = {
    "api": "STIDE",
    "prompt": "TIDE",
    "retrieval": "TI",
    "tool": "RE",
    "model_output": "TI",
}
KIND_OWASP = {
    ("prompt", "T"): ["LLM01"],
    ("prompt", "I"): ["LLM07", "LLM02"],
    ("prompt", "D"): ["LLM10"],
    ("prompt", "E"): ["LLM01", "LLM06"],
    ("retrieval", "T"): ["LLM04", "LLM08"],
    ("retrieval", "I"): ["LLM08", "LLM02"],
    ("tool", "E"): ["LLM06"],
    ("model_output", "T"): ["LLM05"],
    ("model_output", "I"): ["LLM02", "LLM09"],
    ("api", "D"): ["LLM10"],
}


def generate(flows: list[Flow]) -> list[Threat]:
    threats = []
    for f in flows:
        if not f.crosses_boundary:
            continue
        for letter in KIND_STRIDE[f.kind]:
            threats.append(
                Threat(f, letter, KIND_OWASP.get((f.kind, letter), []), likelihood=2, impact=2)
            )
    return threats


PLATFORM = [
    Flow("customer", "api-gateway", "ticket text", True, "api"),
    Flow("api-gateway", "triage", "ticket + tenant id", False, "api"),
    Flow("triage", "llm-provider", "prompt with ticket", True, "prompt"),
    Flow("knowledge-base", "answer-service", "retrieved chunks", True, "retrieval"),
    Flow("agent", "refund-tool", "refund request", True, "tool"),
    Flow("llm-provider", "answer-service", "generated reply", True, "model_output"),
]
RATINGS = {  # (source, target, stride) -> (likelihood, impact, mitigations)
    ("triage", "llm-provider", "T"): (
        3,
        3,
        ["delimit untrusted text", "instruction hierarchy", "output schema validation"],
    ),
    ("triage", "llm-provider", "E"): (
        3,
        3,
        ["least-privilege tools", "human approval for refunds"],
    ),
    ("agent", "refund-tool", "E"): (
        2,
        3,
        ["per-tool scopes", "amount limits", "human approval for refunds"],
    ),
    ("agent", "refund-tool", "R"): (2, 3, ["signed audit log of tool calls"]),
    ("knowledge-base", "answer-service", "T"): (
        2,
        3,
        ["document provenance", "write access review"],
    ),
    ("customer", "api-gateway", "S"): (2, 3, ["OAuth2 + short-lived JWTs"]),
    ("llm-provider", "answer-service", "I"): (
        2,
        3,
        ["PII redaction", "tenant filters on retrieval"],
    ),
}


def platform_model() -> list[Threat]:
    threats = generate(PLATFORM)
    for t in threats:
        if (rating := RATINGS.get((t.flow.source, t.flow.target, t.stride))) is not None:
            t.likelihood, t.impact, t.mitigations = rating[0], rating[1], list(rating[2])
    return threats


def unmitigated(threats: list[Threat], level: str = "high") -> list[Threat]:
    return [t for t in threats if t.level == level and not t.mitigations]


def report(threats: list[Threat]) -> str:
    lines = ["| Flow | Threat | OWASP | Risk | Mitigations |", "|---|---|---|---|---|"]
    for t in sorted(threats, key=lambda t: -t.risk):
        owasp = ", ".join(f"{c} {OWASP_LLM_2025[c]}" for c in t.owasp) or "-"
        lines.append(
            f"| {t.flow.source} -> {t.flow.target} | {STRIDE[t.stride]} | {owasp} | {t.risk} ({t.level}) | "
            f"{'; '.join(t.mitigations) or 'TODO'} |"
        )
    return "\n".join(lines)
