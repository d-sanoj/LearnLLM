# REST and HTTP semantics

Module 08 · Building APIs with FastAPI · lesson 1 of 12

**Goal.** Methods, status codes, idempotency, caching headers and resource design.

## HTTP is the contract

Before writing an API, know what HTTP already defines. **REST** (Roy Fielding's PhD dissertation, 2000) is an architectural style built on HTTP's own semantics: resources identified by URLs, a uniform set of methods, stateless requests and cacheable responses. The current definition of HTTP semantics is **RFC 9110** (June 2022).

## Methods and their guarantees

| Method | Use | Safe | Idempotent |
| --- | --- | --- | --- |
| GET | read | yes | yes |
| HEAD / OPTIONS | metadata | yes | yes |
| PUT | replace a resource | no | yes |
| DELETE | remove | no | yes |
| POST | create or run an action | no | no |
| PATCH | partial update | no | not necessarily |

**Safe** means no side effects; **idempotent** means repeating the request has the same effect as sending it once, so clients may retry it safely. POST is neither, which is why module 17 adds idempotency keys.

## Status codes

2xx success (200 OK, 201 Created with a `Location` header, 204 No Content), 3xx redirection (304 Not Modified), 4xx client errors (400, 401, 403, 404, 409 Conflict, 422 validation, 429), 5xx server errors.

## Caching

`ETag` plus `If-None-Match` lets a client revalidate cheaply: the server answers 304 with no body when nothing changed. `Cache-Control` says how long a response may be reused.

## Code

`http_semantics.py` encodes these rules as data and functions: method properties, status classes, a resource-path checker (plural nouns, no verbs), and ETag generation and conditional GET handling. The tests are a compact reference you can re-read later.

## Exercises

1. Add `Last-Modified` / `If-Modified-Since` handling.
2. Decide the status codes for "ticket already closed" and "ticket does not exist".

## Run it

```bash
cd course/08-fastapi
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-rest-http-basics
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- REST (Fielding, 2000), RFC 9110 (Jun 2022)
