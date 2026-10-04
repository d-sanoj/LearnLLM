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
