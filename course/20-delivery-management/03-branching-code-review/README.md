# Branching, code review and CODEOWNERS

Module 20 · Delivery & Project Management · lesson 3 of 5

**Goal.** Trunk-based development vs GitFlow, review etiquette, templates.

## How code gets into main

**Branching strategies:**

| | GitFlow (Vincent Driessen, January 2010) | Trunk-based development |
|---|---|---|
| Branches | `main`, `develop`, feature, release and hotfix branches | `main` plus short-lived branches (hours to a couple of days) |
| Integration | Late, at merge into `develop`/release | Continuous: small pull requests merged daily |
| Releases | Release branches stabilised over time | From `main`, behind feature flags if incomplete |
| Fits | Versioned products with several supported releases | Services deployed continuously |
