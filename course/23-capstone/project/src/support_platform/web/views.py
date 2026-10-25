"""Jinja2 views: customer chat and the ticket admin page."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates

from support_platform.auth import ROLE_SCOPES, Principal

TEMPLATES = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))
COOKIE, CONV = "sp_token", "sp_conv"
router = APIRouter(include_in_schema=False)


def current_principal(request: Request) -> Principal | None:
    token = request.cookies.get(COOKIE)
    if not token:
        return None
    try:
        principal: Principal = request.app.state.verifier.verify(token)
        return principal
    except PermissionError:
        return None


@router.get("/login")
def dev_login(request: Request, role: str = "customer", tenant: str = "acme") -> Response:
    c = request.app.state.container
    if c.settings.env != "dev" or role not in ROLE_SCOPES:
        raise HTTPException(404)
    token = c.provider.issue(f"dev-{role}", tenant, role, f"{role}@{tenant}.example.com")
    response = RedirectResponse("/admin/tickets" if role != "customer" else "/", status_code=303)
    response.set_cookie(
        COOKIE, token, httponly=True, samesite="lax", secure=c.settings.env != "dev"
    )
    return response


@router.get("/logout")
def logout() -> Response:
    response = RedirectResponse("/", status_code=303)
    response.delete_cookie(COOKIE)
    response.delete_cookie(CONV)
    return response


def _render_chat(
    request: Request, principal: Principal | None, conversation: str | None, status_code: int = 200
) -> HTMLResponse:
    repo = request.app.state.container.repo
    history = repo.history(principal.tenant, conversation) if principal and conversation else []
    return TEMPLATES.TemplateResponse(
        request, "chat.html", {"principal": principal, "history": history}, status_code=status_code
    )


@router.get("/", response_class=HTMLResponse)
def chat_page(request: Request) -> HTMLResponse:
    return _render_chat(request, current_principal(request), request.cookies.get(CONV))


@router.post("/chat", response_class=HTMLResponse)
def chat_post(
    request: Request, question: Annotated[str, Form(min_length=3, max_length=2000)]
) -> HTMLResponse:
    origin = request.headers.get("origin")
    if origin and origin.rstrip("/") != str(request.base_url).rstrip("/"):
        raise HTTPException(403, "cross-site form post")
    principal = current_principal(request)
    if principal is None or "ask" not in principal.scopes:
        return _render_chat(request, None, None, status_code=401)
    c = request.app.state.container
    conversation = request.cookies.get(CONV) or uuid.uuid4().hex
    answer = c.qa.answer(principal, question)
    links = " ".join(f"[{x.n}] {x.title} > {x.heading} ({x.source})" for x in answer.citations)
    c.repo.add_message(principal.tenant, conversation, "user", question)
    c.repo.add_message(
        principal.tenant, conversation, "assistant", f"{answer.answer}\n{links}".strip()
    )
    response = _render_chat(request, principal, conversation)
    response.set_cookie(CONV, conversation, httponly=True, samesite="lax")
    return response


@router.get("/admin/tickets", response_class=HTMLResponse)
def admin_tickets(request: Request) -> HTMLResponse:
    principal = current_principal(request)
    if principal is None or "tickets:read" not in principal.scopes:
        raise HTTPException(403, "agents only")
    repo = request.app.state.container.repo
    return TEMPLATES.TemplateResponse(
        request,
        "admin.html",
        {
            "principal": principal,
            "tickets": repo.list_tickets(principal.tenant),
            "counts": repo.count_by_status(principal.tenant),
        },
    )
