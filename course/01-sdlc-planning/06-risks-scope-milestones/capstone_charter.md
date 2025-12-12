# Charter (draft): AI Support Platform

## Problem
Support agents spend most of their time reading tickets, finding the relevant policy and writing similar answers. Answers are inconsistent and slow.

## Goal
A platform that labels tickets, answers questions from the company's own documents with citations, and drafts replies for an agent to approve.

## Scope (MoSCoW)
- **Must**: ticket triage service, document ingestion, cited answers, authentication, automated tests, evaluation set.
- **Should**: streaming answers, rate limiting, observability, containers and CI.
- **Could**: a small fine-tuned classifier, an admin web page.
- **Won't (v1)**: voice, multi-language support, automatic sending of replies without a human.

## Success measures
- 85% of answers judged grounded on the evaluation set.
- p95 response time under 3 seconds with the local fake models used in tests.
- Every Must requirement covered by a milestone and a test.

## Top risks
Provider outage or price change, poor retrieval quality, personal data in tickets, scope creep.

## Milestones
1. Triage service with tests.
2. Ingestion and retrieval over a sample policy set.
3. Cited answers with an evaluation gate.
4. Authentication and rate limits.
5. Containers, CI and runbook.
