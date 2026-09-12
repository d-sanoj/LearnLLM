# Partitioning, replication and consistency

Module 19 · System Design for AI Services · lesson 11 of 12

**Goal.** Sharding, replication and CAP/PACELC trade-offs; tenant isolation for vector indexes.

## Splitting data and living with replicas

**Partitioning (sharding)** spreads data across nodes:

| Scheme | How | Strength | Weakness |
|---|---|---|---|
| Hash | `hash(key) mod N` or a hash ring | Even spread | Range queries hit every shard; resharding moves data (rings move less) |
| Range | Key ranges per shard | Range scans | Hot spots (all new tickets land on the last shard) |
| Directory / tenant | Lookup table: tenant → shard | Isolation, moving big tenants alone | The directory is a dependency |

**Replication** copies each partition to several nodes for availability and read scaling. With a leader and followers, writes go to the leader; followers lag, so a read from a follower can be **stale**. **Quorums** (`W + R > N`) guarantee a read overlaps the latest write.

**CAP** (Brewer's conjecture 2000, proven by Gilbert and Lynch 2002): during a network **partition**, a system must choose between **consistency** and **availability**. **PACELC** (Abadi, 2012) adds: **else**, in normal operation, trade **latency** against **consistency**. A ticket's status should be consistent (leader reads, PC/EC), while a "similar tickets" vector search can tolerate slightly stale replicas (PA/EL).

**Tenant isolation for vector indexes.** Options: one shared index with a mandatory tenant filter (cheap, risky if a filter is forgotten), a namespace/partition per tenant (good default), or a separate index per large tenant (strongest isolation, highest cost). Whatever the choice, enforce the tenant in the data access layer, not in prompts.

## Code

`partitioning.py` implements hash and range partitioners with a skew report, a directory partitioner for tenants with tenant moves, a replicated store simulation with replication lag showing stale follower reads and quorum reads, and a per-tenant vector index router that refuses queries without a tenant. Tests cover each.

## Exercises

1. Show the hot-spot problem: range-partition tickets by creation time and measure the write share of the last shard.
2. Add read-your-writes consistency: route a user's reads to the leader for 5 seconds after they write.

## Run it

```bash
cd course/19-system-design
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 11-partitioning-consistency
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- CAP (2000/2002), PACELC (2012)
