"""FastAPI routes: /authorize, /token and the JWKS endpoint."""

from __future__ import annotations

import secrets
import time
from typing import Any
from urllib.parse import parse_qsl, urlencode

from authlib.common.security import generate_token
from authlib.oauth2.rfc7636 import create_s256_code_challenge
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse

from authserver.store import Store


def oauth_error(error: str, status: int = 400) -> JSONResponse:
    return JSONResponse({"error": error}, status_code=status, headers={"Cache-Control": "no-store"})


def create_app(store: Store) -> FastAPI:
    app = FastAPI(title="mini-auth-server")

    @app.get("/.well-known/jwks.json")
    def jwks() -> dict[str, Any]:
        return store.jwks()

    @app.get("/authorize")
    def authorize(
        client_id: str,
        redirect_uri: str,
        state: str,
        code_challenge: str,
        code_challenge_method: str = "S256",
        scope: str = "",
        login_hint: str = "",
    ) -> RedirectResponse:
        client = store.clients.get(client_id)
        if client is None or redirect_uri not in client.redirect_uris:
            raise HTTPException(400, "invalid client or redirect_uri")  # never redirect here
        if code_challenge_method != "S256" or not login_hint:
            return RedirectResponse(
                f"{redirect_uri}?{urlencode({'error': 'invalid_request', 'state': state})}"
            )
        granted = " ".join(sorted(set(scope.split()) & client.scopes))
        code = generate_token(32)
        store.codes[code] = {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "challenge": code_challenge,
            "sub": login_hint,
            "scope": granted,
            "exp": time.time() + 60,
        }
        return RedirectResponse(
            f"{redirect_uri}?{urlencode({'code': code, 'state': state})}", status_code=302
        )

    @app.post("/token")
    async def token(request: Request) -> JSONResponse:
        form = dict(parse_qsl((await request.body()).decode()))
        grant = form.get("grant_type")
        client = store.clients.get(form.get("client_id", ""))
        if client is None:
            return oauth_error("invalid_client", 401)
        if client.secret is not None and not secrets.compare_digest(
            form.get("client_secret", ""), client.secret
        ):
            return oauth_error("invalid_client", 401)

        if grant == "authorization_code":
            data = store.codes.pop(form.get("code", ""), None)
            if (
                data is None
                or data["exp"] < time.time()
                or data["client_id"] != client.client_id
                or data["redirect_uri"] != form.get("redirect_uri")
                or create_s256_code_challenge(form.get("code_verifier", "")) != data["challenge"]
            ):
                return oauth_error("invalid_grant")
            sub, scope = data["sub"], data["scope"]
        elif grant == "refresh_token":
            old = form.get("refresh_token", "")
            if old in store.used_refresh:  # replay: revoke every refresh token of this user
                for t in [
                    t for t, v in store.refresh.items() if v["client_id"] == client.client_id
                ]:
                    del store.refresh[t]
                return oauth_error("invalid_grant")
            data = store.refresh.pop(old, None)
            if data is None or data["client_id"] != client.client_id:
                return oauth_error("invalid_grant")
            store.used_refresh.add(old)
            sub, scope = data["sub"], data["scope"]
        elif grant == "client_credentials":
            if client.secret is None:
                return oauth_error("unauthorized_client")
            sub = client.client_id
            scope = " ".join(sorted(set(form.get("scope", "").split()) & client.scopes))
        else:
            return oauth_error("unsupported_grant_type")

        body: dict[str, Any] = {
            "access_token": store.access_token(sub, client.client_id, scope),
            "token_type": "Bearer",
            "expires_in": store.access_ttl,
            "scope": scope,
        }
        if grant != "client_credentials":
            body["refresh_token"] = store.new_refresh(sub, client.client_id, scope)
        return JSONResponse(body, headers={"Cache-Control": "no-store"})

    return app
