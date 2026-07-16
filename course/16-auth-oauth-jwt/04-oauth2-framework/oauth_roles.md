# OAuth roles: a worked example

Scenario: *NoteBot*, a web app, wants to summarise documents from a user's *DocsHub* account.

| Role | In this scenario |
|---|---|
| Resource owner | Priya, who owns the DocsHub documents |
| Client | NoteBot's backend (confidential client with a client secret) |
| Authorization server | `auth.docshub.example` |
| Resource server | `api.docshub.example` |

1. NoteBot redirects Priya to `auth.docshub.example/authorize?response_type=code&client_id=notebot&scope=docs:read&state=...&code_challenge=...`.
2. Priya signs in to DocsHub (NoteBot never sees her password) and approves `docs:read`.
3. DocsHub redirects back to NoteBot with a one-time `code`.
4. NoteBot's backend exchanges the code (plus its secret and the PKCE verifier) for an access token and a refresh token.
5. NoteBot calls `api.docshub.example/docs` with `Authorization: Bearer <access token>`. The API checks signature, expiry, audience and the `docs:read` scope.

What NoteBot cannot do: delete documents (no `docs:write` scope) or access another user's documents (the token's `sub` is Priya).
