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
