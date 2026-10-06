# Project charter: AI Support Platform

## Problem
Customers wait hours for answers that already exist in the help centre, and agents spend most of their time on
repetitive questions. Tickets that do need a human arrive without the context needed to resolve them.

## Goals
1. Answer common questions instantly with responses grounded in help-centre articles, always with citations.
2. Refuse, rather than guess, when the help centre does not cover a question, and offer to open a ticket.
3. Let an assistant agent search knowledge and file well-formed tickets, with human approval for risky actions.
4. Give support staff a simple view of tickets and conversations.

## Non-goals
- Taking payments, issuing refunds or changing accounts automatically.
- Voice, phone or social-media channels.
- Training a large model; we use hosted or small local models behind a gateway.

## Stakeholders
| Role | Interest |
|---|---|
| Customers | Fast, correct answers; easy escalation |
| Support agents | Fewer repetitive tickets; better context |
| Support lead (sponsor) | Cost and quality metrics |
| Security and privacy | Data protection, auditability |

## Success metrics (first 8 weeks after launch)
| Metric | Baseline | Target |
|---|---|---|
| Questions answered without a ticket | 0 % | 40 % |
| Answer groundedness on the golden set | n/a | >= 0.9 |
| Wrong-answer reports per 1,000 answers | n/a | < 5 |
| p95 time to first token | n/a | < 2 s |
| Cost per answered question | n/a | < $0.01 |

## Constraints
- Python 3.12, FastAPI, SQL database, container deployment.
- Personal data is redacted before reaching any third-party model.
- Every change goes through review and CI (lint, types, tests, evaluation gate).

## Risks
| Risk | Mitigation |
|---|---|
| Hallucinated answers | Retrieval with citations, refusal threshold, evaluation gate |
| Prompt injection via documents or tickets | Defence in depth (module 22), least-privilege tools |
| Cost overrun | Gateway budgets, caching, small models for routing |
| Low adoption by agents | Involve agents in UI review from week 2 |

## Milestones
1. Foundations: charter, architecture, scaffold, data, auth.
2. Knowledge: ingestion, retrieval, gateway, Q&A API.
3. Assistant: agent tools, evaluation gate, observability, limits.
4. Hardening: security, intent router, UI, containers, CI/CD.
5. Release: load test, Kubernetes, v1.0.0, retrospective.
