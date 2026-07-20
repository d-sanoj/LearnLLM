# RBAC, ABAC and multi-tenancy

Module 16 · AuthN/AuthZ: OAuth2, OIDC & JWT · lesson 9 of 10

**Goal.** Roles, attributes and tenant isolation, with a small policy engine and tests.

## Who may do what, to which resource

| Model | Decision based on | Example |
|---|---|---|
| **RBAC** (role-based; ANSI standard 2004) | The caller's roles | `admin` may manage keys |
| **ABAC** (attribute-based; NIST SP 800-162, 2014) | Attributes of subject, resource, action and context | A user may read documents whose `tenant` equals theirs and whose `classification` is at most their clearance |
| **ReBAC** (relationship-based) | Relationships in a graph | Editors of a folder may edit its files |

Policy engines such as **Open Policy Agent** (OPA, open-sourced in 2016) evaluate policies written separately from application code, so they can be reviewed, tested and versioned.

**Principles that hold in every model:**

- **Default deny:** if no rule allows, the answer is no.
- **Deny overrides:** an explicit deny beats any allow.
- **Tenant isolation first:** in a multi-tenant AI product, cross-tenant access should be impossible by construction (filters in queries and in retrieval), with the policy as a second line of defence.
- **Explainability:** return which rule decided, for audits and debugging.

## Code

`policy.py` is a small ABAC engine: rules have an effect, actions and a condition function over `(subject, resource, context)`. It applies default deny and deny overrides and reports the deciding rule. The example policy covers tenant isolation, document classification, owners editing their own prompts, and a break-glass rule for support staff that requires a ticket id. Tests cover each case.

## Exercises

1. Add a time-of-day condition for exporting data.
2. Port two rules to OPA's Rego and compare readability.

## Run it

```bash
cd course/16-auth-oauth-jwt
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 09-authorization-models
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- RBAC (2004), ABAC (NIST, 2014), OPA (2016)
