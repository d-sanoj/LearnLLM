"""Agent chat and ticket listing endpoints."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field

from support_platform.agent import Agent, RuleBasedPlanner
from support_platform.auth import Principal, require_scopes
from support_platform.tools import ToolContext

router = APIRouter(tags=["agent"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=2000)
    approve: str | None = None


def user_id_for(request: Request, principal: Principal) -> int:
    repo = request.app.state.container.repo
    email = principal.email or f"{principal.sub}@users.invalid"
    user = repo.get_user(principal.tenant, email) or repo.add_user(
        principal.tenant, email, principal.role
    )
    return int(user.id)


@router.post("/agent/chat")
def agent_chat(
    body: ChatRequest,
    request: Request,
    principal: Annotated[Principal, Depends(require_scopes("ask"))],
) -> dict[str, Any]:
    c = request.app.state.container
    if not hasattr(request.app.state, "agent"):
        request.app.state.agent = Agent(RuleBasedPlanner())
    ctx = ToolContext(principal, c.repo, c.retriever, user_id_for(request, principal))
    result = request.app.state.agent.run(ctx, body.message, approve=body.approve)
    return {
        "answer": result.answer,
        "steps": result.steps,
        "pending_approval": result.pending_approval,
    }


@router.get("/tickets")
def list_tickets(
    request: Request,
    principal: Annotated[Principal, Depends(require_scopes("tickets:read:own"))],
    status: str | None = None,
) -> list[dict[str, Any]]:
    repo = request.app.state.container.repo
    own = None if "tickets:read" in principal.scopes else user_id_for(request, principal)
    return [
        {
            "id": t.id,
            "subject": t.subject,
            "category": t.category,
            "priority": t.priority,
            "status": t.status,
        }
        for t in repo.list_tickets(principal.tenant, status=status, user_id=own)
    ]
