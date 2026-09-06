# Scalability and load balancing

Module 19 · System Design for AI Services · lesson 3 of 12

**Goal.** Round-robin, least-connections and consistent hashing implemented and simulated.

## Spreading load across replicas

Horizontal scaling adds replicas; a **load balancer** decides which replica gets each request.

| Algorithm | How | Good when |
|---|---|---|
| Round robin | Next replica in turn | Requests cost about the same |
| Least connections | Replica with fewest in-flight requests | Request durations vary a lot, as with LLM generation |
| Power of two choices | Pick two at random, take the less loaded | Near least-connections quality without global state |
| **Consistent hashing** (Karger et al., 1997) | Hash keys onto a ring; each key goes to the next replica clockwise; virtual nodes even out the ring | Sticky routing: caches, sessions, per-tenant KV/prefix caches |

For LLM serving, *where* a request lands matters beyond balance: routing a conversation to the replica that already holds its prompt prefix in cache saves prefill compute. Consistent hashing on conversation or tenant id gives that stickiness, and when a replica is added only about `1/N` of keys move.

## Code

`balancers.py` implements round robin, least connections, power of two choices and a consistent-hash ring with virtual nodes, and a small discrete-time simulation where request durations are heavy-tailed (like LLM outputs). Tests check behaviour (least connections beats round robin on the maximum queue under variable durations), that the ring is deterministic, and that adding a node moves roughly `1/N` of keys.

## Exercises

1. Add weighted round robin for replicas with different GPU types.
2. Measure the key movement when removing a node with 10 vs 200 virtual nodes.

## Run it

```bash
cd course/19-system-design
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-scalability-load-balancing
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Consistent hashing (Karger, 1997)
