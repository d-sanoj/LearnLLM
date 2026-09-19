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

For services with CI/CD (modules 17 and 21), trunk-based development with feature flags is the common default: smaller merges, fewer conflicts and a `main` that is always releasable. Driessen himself later noted GitFlow suits explicitly versioned software better than continuously delivered web apps.

**Code review** catches defects, spreads knowledge and keeps the codebase consistent. Good practice:

- Small PRs (a few hundred lines at most) with a description of *why*, how it was tested and any risk.
- Authors review their own diff first; reviewers answer within a working day.
- Comments are about the code, phrased as questions or suggestions; mark nits as nits; approve when it is better than before, not when it is perfect.
- Automate style (ruff, mypy, pre-commit) so humans discuss design and correctness.
- AI-specific: prompt and model changes need evaluation results in the PR, like performance-sensitive code needs benchmarks.

This lesson adds two repository files that GitHub uses automatically: **`.github/pull_request_template.md`**, pre-filled into every new pull request, and **`.github/CODEOWNERS`** (a GitHub feature since July 2017), which requests reviews from owners of the paths a PR touches. `review_checklist.md` is the reviewer's side.

## Code

No Python this time: the deliverables are the template, the CODEOWNERS file and the checklist. Read them, then open a small PR against your own fork to see the template in action.

## Exercises

1. Add a CODEOWNERS rule that sends changes under `course/22-security-responsible-ai/` to a security reviewer team.
2. Write a short ADR on whether this course repository should use trunk-based development or GitFlow.

## Run it

```bash
cd course/20-delivery-management
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-branching-code-review
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- GitFlow (Jan 2010), CODEOWNERS (2017)
