# Testing microservices I: unit and component

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 13 of 18

**Goal.** Test pyramid applied; in-process component tests with ASGI transport.

## The test pyramid, applied

Mike Cohn's **test pyramid** (popularised 2009) says: many fast unit tests, fewer component/service tests, very few end-to-end tests. For microservices the layers are:

| Layer | Scope | Speed | Here |
|---|---|---|---|
| Unit | One function or class, no I/O | Microseconds | `classify`, `can_transition`, `resolve` |
| Component | One service in-process, real HTTP layer, fakes for its dependencies | Milliseconds | tickets app over `httpx.ASGITransport` |
| Contract | The agreement between two services | Milliseconds | lesson 14 |
| End-to-end | Several services as real processes | Seconds | lesson 15 |
