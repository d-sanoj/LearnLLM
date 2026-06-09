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
