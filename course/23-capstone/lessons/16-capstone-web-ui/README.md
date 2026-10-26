# Web UI: the MVC view

Module 23 · Capstone: AI Support Platform · lesson 16 of 22

**Goal.** Server-rendered chat and admin pages (Jinja2) closing the MVC loop.

## Closing the MVC loop

Module 04 introduced Model-View-Controller. In the capstone, the **models** are the domain and services, the **controllers** are FastAPI routes, and this lesson adds server-rendered **views** with **Jinja2** templates (FR-6):

- `GET /` and `POST /chat`: a chat page for customers. The form posts a question; the controller calls the same `QAService` as the API, stores both turns as `Message` rows, and renders the conversation with **citations as links to the source articles**.
- `GET /admin/tickets`: a ticket table for agents and admins (scope `tickets:read`), with counts per status.
- `GET /login?role=...` exists **only when `SP_ENV=dev`**: it signs in through the mini identity provider and stores the access token in an **HttpOnly, SameSite=Lax cookie**. In production, login goes through the real provider's authorization code flow (lesson 05).

Security details that matter in server-rendered pages: Jinja2 **autoescaping** is on for `.html` templates, so a question containing `<script>` is shown as text, not executed; the cookie is not readable from JavaScript; and `SameSite=Lax` plus an `Origin` check on `POST /chat` defend against cross-site form posts.

Compare with the Gradio chat UI from your Day 4 notebook: Gradio is faster for demos, while templates give full control over markup, auth and accessibility in a product.

## Exercises

1. Stream answers into the page with a few lines of JavaScript reading `/ask/stream`.
2. Add a "Was this helpful?" button that records feedback for the evaluation set.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Jinja2 (2008)

## See also

Compare with your Day 4 Gradio notebook (`Notebooks/day4.ipynb`).
