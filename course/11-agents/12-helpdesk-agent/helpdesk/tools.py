"""Helpdesk tools: knowledge base search and ticketing."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

KB = {
    "kb-vpn": "VPN troubleshooting: restart the VPN client, then check you are on the corporate Wi-Fi.",
    "kb-printer": "Printer error E1047 means the paper tray is empty. Refill it and press resume.",
    "kb-mfa": "To set up MFA, install the authenticator app and scan the QR code on the security page.",
}


def search_kb(query: str) -> list[dict[str, str]]:
    q = set(re.findall(r"[a-z0-9]+", query.lower()))
    scored = [
        (len(q & set(re.findall(r"[a-z0-9]+", text.lower()))), kid) for kid, text in KB.items()
    ]
    return [
        {"id": kid, "text": KB[kid]} for score, kid in sorted(scored, reverse=True) if score > 0
    ][:2]


@dataclass
class Tickets:
    items: dict[str, dict[str, str]] = field(default_factory=dict)
    resets: list[str] = field(default_factory=list)

    def create_ticket(self, title: str, priority: str = "normal") -> dict[str, str]:
        if priority not in {"low", "normal", "high"}:
            raise ValueError("priority must be low, normal or high")
        tid = f"T-{len(self.items) + 1}"
        self.items[tid] = {"title": title, "priority": priority, "status": "open"}
        return {"id": tid, **self.items[tid]}

    def get_ticket_status(self, ticket_id: str) -> dict[str, str]:
        if ticket_id not in self.items:
            raise KeyError(f"no ticket {ticket_id}")
        return {"id": ticket_id, "status": self.items[ticket_id]["status"]}

    def reset_password(self, username: str) -> dict[str, str]:
        self.resets.append(username)
        return {"username": username, "result": "reset link sent"}


SIDE_EFFECTS = {"reset_password"}
