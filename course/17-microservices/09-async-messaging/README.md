# Asynchronous messaging and events

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 9 of 18

**Goal.** Pub/sub with an in-memory broker and Redis Streams via fakeredis.

## Talking through events

Synchronous calls couple availability: if triage is down, a synchronous `POST /tickets` that calls triage fails too. With **asynchronous messaging**, the tickets service publishes `TicketOpened` and returns; triage consumes it whenever it can.

Brokers in common use: **RabbitMQ** (2007, queues and routing), **Apache Kafka** (open-sourced 2011, partitioned durable logs) and **Redis Streams** (Redis 5.0, October 2018), which this module uses because it is light to run.

Concepts that carry over between brokers:

- **Topic/stream:** a named, ordered sequence of messages.
- **Consumer group:** consumers sharing the work of one stream; each message goes to one member of the group, while different groups each get every message (triage and knowledge both receive `TicketOpened`).
- **Acknowledgement:** a message stays *pending* until acknowledged; if a consumer crashes, pending messages can be claimed by another member. This gives **at-least-once** delivery, so consumers must be idempotent (lesson 11).
- **Event schema and version:** events are contracts too. Include `type`, `version`, `id` and `occurred_at`, and only add fields within a version.

## Code

`events.py` defines versioned event dataclasses with serialisation. `broker.py` provides an in-memory broker with consumer-group semantics (for unit tests) and a `RedisStreamsBus` that uses `XADD`, `XREADGROUP`, `XACK` and `XAUTOCLAIM`; tests run it against **fakeredis**, so no Redis server is needed. Tests cover fan-out across groups, load sharing within a group, pending messages after a crash and reclaiming them.

## Exercises

1. Add a dead-letter stream for messages that fail three times.
2. Add `TicketTriaged` v2 with a `confidence` field and keep v1 consumers working.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 09-async-messaging
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- RabbitMQ (2007), Kafka (2011), Redis Streams (Oct 2018)
