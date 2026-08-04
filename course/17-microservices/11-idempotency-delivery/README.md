# Idempotency and delivery guarantees

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 11 of 18

**Goal.** At-least-once delivery, idempotent consumers and idempotency keys.

## Doing things exactly once (effectively)

Networks and brokers give you **at-least-once** delivery: a message is redelivered if the acknowledgement is lost, and a client retries a request whose response timed out. **Exactly-once delivery** is not something you get for free; **exactly-once processing** is achieved by making handlers **idempotent**.

Two tools:

- **Idempotent consumers:** record processed message ids (in the same transaction as the side effect, when possible) and skip duplicates. Natural idempotency also helps: "set status to resolved" is safe to repeat, "add 10 credits" is not.
- **Idempotency keys** for HTTP (popularised by Stripe's API, 2015): the client sends `Idempotency-Key: <uuid>` with a `POST`. The server stores the key with a fingerprint of the request and the response. A retry with the same key and body gets the **stored response** without re-executing; the same key with a different body is an error (`422`); a retry while the first request is still running gets `409`. Keys expire after a retention window (e.g. 24 hours).

## Code

`dedupe.py` has an `IdempotentConsumer` (processed-id set, with a bounded memory option) and an `IdempotencyStore` plus a FastAPI app that creates refunds with idempotency keys. Tests simulate redelivery, client retries after a timeout, key reuse with a different body, concurrent in-flight requests and expiry.

## Exercises

1. Persist the idempotency store in SQLite in the same transaction as the refund.
2. Add the `Idempotent-Replayed: true` response header on replays.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 11-idempotency-delivery
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Idempotency keys (Stripe API, 2015)
