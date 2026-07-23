# Context map: AI Support Platform

```text
            Identity
               |
               v
Gateway --> Ticketing --(TicketOpened)--> Triage
               |                            |
               +---(TicketOpened)------> Knowledge (suggest articles)
               ^                            |
               +-----(TicketTriaged)--------+ (Ticketing stores triage results by consuming the event)
```

Arrows point from upstream to downstream. Note the event loop between Ticketing and Triage is asynchronous: Ticketing *consumes* `TicketTriaged` but never depends on Triage being up. In the dependency graph below only *synchronous, compile-time or contract* dependencies count:

| From | Depends on | Kind |
|---|---|---|
| Gateway | Ticketing, Triage, Identity | sync HTTP |
| Ticketing | Identity | token verification (JWKS) |
| Triage | Ticketing events | async |
| Knowledge | Ticketing events | async |

Domain events found in the event storming session: `TicketOpened`, `TicketTriaged`, `ReplyDrafted`, `ReplySent`, `TicketResolved`, `ArticlePublished`, `UserInvited`.
