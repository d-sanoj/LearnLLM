# Preference tuning and DPO

Module 13 · Fine-Tuning · lesson 9 of 10

**Goal.** DPO loss from scratch plus a dry-run TRL DPO config on toy preference pairs.

## Learning from preferences

SFT teaches *what* a good answer looks like; preference tuning teaches *which of two answers is better*. Data are triples: a prompt, a **chosen** response and a **rejected** response.

The classic RLHF pipeline trains a reward model on preferences and then optimises the policy with PPO. **Direct Preference Optimization** (DPO; Rafailov et al., May 2023) skips both the reward model and RL. Its loss pushes up the log-probability of chosen responses relative to rejected ones, measured *relative to a frozen reference model* (usually the SFT model):

`L = −log σ( β · [ (log π(y_w|x) − log π_ref(y_w|x)) − (log π(y_l|x) − log π_ref(y_l|x)) ] )`

- `β` (often 0.1) controls how far the policy may drift from the reference.
- The bracket is the **implicit reward margin**; accuracy is the share of pairs with a positive margin.
- Sequence log-probabilities are sums of token log-probs over the *response* tokens only.

Variants (IPO, KTO, ORPO, SimPO) change the loss or remove the reference model; TRL implements many behind `loss_type`.

## Code

`dpo_demo.py` implements sequence log-probabilities from logits with a response mask, the DPO loss and reward accuracy in PyTorch, and trains a tiny policy (a bigram language model over a toy vocabulary) for a few steps to prefer polite answers. It also builds a TRL `DPOConfig` in **dry-run** form (constructed and inspected, not trained) so you can see the real knobs. Tests check the loss against a hand computation, that the loss is log 2 when policy equals reference, that training raises reward accuracy, and the config values.

## Exercises

1. Implement the IPO loss variant and compare its behaviour with large margins.
2. Run TRL's `DPOTrainer` on SmolLM2-135M-Instruct with 20 preference pairs.

## Run it

```bash
cd course/13-fine-tuning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 09-preference-dpo
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- DPO (May 2023)
