# Architecture review checklist

Use for design documents and for pull requests that change structure.

## Drivers
- [ ] Which quality attribute scenarios does this change affect? Are their measures still met?
- [ ] Is there a new trade-off? Is the decision recorded as an ADR?

## Structure
- [ ] Do dependencies still point inwards (api → service → domain)? Do import-linter contracts pass?
- [ ] Is each new component owned by a team, listed in the service catalog?
- [ ] Is there a simpler option (an existing store or service) that was considered?

## Data
- [ ] Who owns any new data? How is it backed up, retained and deleted?
- [ ] Does any personal data or prompt content leave its tenant or region?

## Operations
- [ ] Health checks, metrics, logs and traces for new components?
- [ ] Failure modes: what happens when a new dependency is slow or down?
- [ ] Cost estimate at expected and 10× load?

## Security and AI
- [ ] Authorization enforced in code for every new endpoint and tool?
- [ ] Prompt injection paths considered for any new model input?
- [ ] Evaluation set updated for any change to prompts or models?
