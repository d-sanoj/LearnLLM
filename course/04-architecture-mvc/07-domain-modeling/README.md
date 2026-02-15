# Domain modelling (DDD-lite)

Module 04 · Layered Architecture & MVC · lesson 7 of 7

**Goal.** Entities, value objects and aggregates; module project: Ticket Triage service end to end.

## Model the business, not the database

**Domain-Driven Design** (Eric Evans, *Domain-Driven Design: Tackling Complexity in the Heart of Software*, August 2003) argues that code should use the language of the business and keep rules inside the domain objects. The "lite" version used here needs three building blocks:

- **Entity**: has an identity that persists as its data changes (a `Ticket`).
- **Value object**: defined by its values, immutable and validated on creation (`Email`, `Priority`).
- **Aggregate**: a cluster of objects changed through one root that protects the invariants (a `Ticket` with its `Comment`s; you add comments through the ticket).

Rules such as "a closed ticket cannot receive comments" live in the entity, so no caller can forget them. This is the opposite of an **anemic domain model**, where objects are bags of fields and rules are scattered in services.
