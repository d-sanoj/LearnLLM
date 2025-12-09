# Example requirements: Ticket Triage service

## Story 1
As a support agent, I want new tickets labelled with a category so that I can route them without reading each one.

```text
Given a ticket mentioning "password reset"
When the triage service classifies it
Then the category is "account-access"
```

## Story 2
As a team lead, I want to see how many tickets are labelled incorrectly each week so that I can decide when to retrain or adjust prompts.

```text
Given 100 labelled tickets and 8 human corrections
When the weekly report is generated
Then it shows 92% agreement
```

## Story 3
As a security officer, I want personal data redacted before tickets leave our network so that we meet our privacy policy.

```text
Given a ticket containing an email address
When the ticket is prepared for the model
Then the email address is replaced by a placeholder
```
