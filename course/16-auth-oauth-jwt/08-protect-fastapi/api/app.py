"""Conversation API protected by JWT scopes and ownership checks."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

from api.security import TokenVerifier, User, require_scopes

Reader = Annotated[User, Depends(require_scopes("chat:read"))]
Writer = Annotated[User, Depends(require_scopes("chat:write"))]


class Message(BaseModel):
    text: str


def create_app(verifier: TokenVerifier) -> FastAPI:
    app = FastAPI(title="protected-chat")
    app.state.verifier = verifier
    conversations: dict[str, dict[str, list[str] | str]] = {}

    @app.post("/conversations/{cid}", status_code=201)
    def write(cid: str, msg: Message, user: Writer) -> dict[str, int]:
        conv = conversations.setdefault(cid, {"owner": user.sub, "messages": []})
        if conv["owner"] != user.sub:
            raise HTTPException(403, "not your conversation")
        messages = conv["messages"]
        assert isinstance(messages, list)
        messages.append(msg.text)
        return {"count": len(messages)}

    @app.get("/conversations/{cid}")
    def read(cid: str, user: Reader) -> dict[str, list[str] | str]:
        conv = conversations.get(cid)
        if conv is None or conv["owner"] != user.sub:
            raise HTTPException(404, "not found")  # don't reveal other users' ids
        return conv

    return app
