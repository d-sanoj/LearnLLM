# API design standards

Module 08 · Building APIs with FastAPI · lesson 12 of 12

**Goal.** Versioning, pagination, idempotency keys, error format; module project: Ticket Triage API in MVC layers.

## Conventions that make APIs pleasant and safe

Consistency matters more than any single choice. Write the conventions down (an API style guide) and enforce them in review and tests.

- **Versioning**: put the major version in the path (`/v1/...`); add fields freely, never remove or rename within a version. Breaking changes mean `/v2` and a deprecation period.
- **Pagination**: never return unbounded lists. Offset pagination (`?limit=&offset=`) is simple; **cursor pagination** (an opaque `next_cursor` encoding the last seen key) stays fast and stable while data changes.
- **Idempotency keys**: clients send `Idempotency-Key` on POST; the server stores the first response and returns it for retries with the same key, so a timeout-and-retry never creates two tickets. (Stripe popularised the pattern; an IETF draft standardises the header.)
- **Errors**: RFC 9457 Problem Details (previous lessons).
- **Naming**: plural nouns, kebab-case paths, snake_case JSON fields, ISO 8601 UTC timestamps.
- **Documentation**: an accurate OpenAPI 3.1 document (OpenAPI 3.1 was released in February 2021).

## Module project: Ticket Triage API

This lesson assembles the module into a small layered (MVC) service: `app/models.py` (domain), `app/service.py` (rules, including keyword triage), `app/api.py` (controllers and response schemas), plus `app/pagination.py` (cursor encoding) and `app/idempotency.py` (an idempotency store). `test_standards.py` tests cursor pagination across pages, idempotent creation with the same and with a mismatched payload (422), and the versioned routes.

## Exercises

1. Add `ETag` support to `GET /v1/tickets/{id}`.
2. Expire idempotency records after 24 hours.

## Run it

```bash
cd course/08-fastapi
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 12-api-design-standards
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- RFC 9457 (Jul 2023), OpenAPI 3.1 (Feb 2021)
