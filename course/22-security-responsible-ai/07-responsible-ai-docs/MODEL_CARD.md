# Model card: triage classifier

## Model details
- Owner: AI Support Platform team (contact: ai-platform@example.com)
- Version: 1.3.0, prompt version 7, base model small-model-2026-08
- Type: LLM-based text classifier returning one of billing, technical, shipping, account, other

## Intended use
Route incoming customer support tickets to the right queue. A human agent always handles the ticket.

## Out-of-scope uses
- Making refund, credit or account-closure decisions
- Assessing customers' creditworthiness or eligibility for any service
- Any use outside customer support

## Factors
Ticket language (English, Spanish), customer tier (free, paid), channel (email, chat).

## Metrics
| Metric | Group | Value | Dataset |
|---|---|---|---|
| Macro F1 | all | 0.91 | triage-eval-2026-09 |
| Macro F1 | language=en | 0.92 | triage-eval-2026-09 |
| Macro F1 | language=es | 0.88 | triage-eval-2026-09 |
| Macro F1 | tier=free | 0.90 | triage-eval-2026-09 |
| Macro F1 | tier=paid | 0.91 | triage-eval-2026-09 |

## Evaluation data
triage-eval-2026-09, described in DATASHEET.md.

## Ethical considerations
Lower performance on Spanish tickets could delay help for Spanish-speaking customers; we monitor the gap weekly and
route low-confidence tickets to the general queue. Ticket text may contain personal data and is redacted before
being sent to the model provider.

## Caveats and recommendations
Re-evaluate when new product lines launch. Do not use confidence scores as probabilities without calibration.
