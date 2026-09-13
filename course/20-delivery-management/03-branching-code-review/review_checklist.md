# Reviewer checklist

## Before reading the code
- [ ] Does the description say what changes, why, and how it was tested?
- [ ] Is the PR small enough to review well? If not, ask to split it.

## Correctness
- [ ] Does the code do what the description says, including edge cases and errors?
- [ ] Are there tests for the new behaviour, and do they fail without the change?
- [ ] For LLM features: are model outputs validated, with a fallback for invalid output?

## Design
- [ ] Does it respect layer and service boundaries (import contracts, API contracts)?
- [ ] Is anything duplicated that already exists elsewhere in the repository?
- [ ] Are names clear to someone new to this code?

## Operations and security
- [ ] Timeouts on external calls, no unbounded loops or queues?
- [ ] Secrets from the environment, never in code? No personal data in logs?
- [ ] Authorization checked in code for new endpoints and tools?

## Tone
- Phrase comments as questions or suggestions; label nits as "nit:".
- Approve when the change makes the code better, even if you would have written it differently.
