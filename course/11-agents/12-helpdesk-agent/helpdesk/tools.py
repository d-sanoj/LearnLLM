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
