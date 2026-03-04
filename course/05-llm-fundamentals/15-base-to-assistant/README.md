# From base model to assistant

Module 05 · LLM Fundamentals · lesson 15 of 15

**Goal.** Pretraining, SFT, RLHF and DPO explained; render chat templates for several formats.

## From text predictor to helpful assistant

A pretrained **base model** only continues text. Ask it a question and it may write three more questions. Chat assistants are made in stages:

1. **Pretraining** on trillions of tokens of text: learns language and facts.
2. **Supervised fine-tuning (SFT)** on example conversations: learns the *format* of being an assistant.
3. **Preference tuning**: learns which answers people prefer.
   - **RLHF**: train a reward model on human comparisons, then optimise the model with reinforcement learning (PPO). *InstructGPT* (Ouyang et al., March 2022) made this famous; ChatGPT (November 2022) used the same recipe.
   - **DPO** (Rafailov et al., May 2023) optimises directly on preference pairs without a separate reward model or RL loop, and is now the common default for open models.

You will run small versions of SFT and DPO in module 13.

## Chat templates

Conversations are flattened into a single token sequence using a **chat template** with special tokens marking roles. Each model family has its own; using the wrong one silently degrades quality. Common formats:

- **ChatML** (introduced by OpenAI in March 2023 and adopted by many open models, including SmolLM2-Instruct): `<|im_start|>user\n...<|im_end|>`.
- **Llama 2** (July 2023): `[INST] ... [/INST]` with an optional `<<SYS>>` block.
- **Zephyr** (October 2023): `<|user|>\n...</s>`.

Tokenizers ship the template as Jinja, and `tokenizer.apply_chat_template()` renders it. `add_generation_prompt=True` appends the opening of the assistant turn so the model writes the reply.

## Code

`chat_template.py` renders all three formats by hand from a list of messages. The test compares the hand-written ChatML rendering with the official template of `HuggingFaceTB/SmolLM2-135M-Instruct` (downloads only tokenizer files), so you can see that "chat" is just text with markers.

## Exercises

1. Render a conversation without a system message using SmolLM2's template and find the default system prompt it inserts.
2. Add a renderer for one more model family from its tokenizer's template.

## Run it

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 15-base-to-assistant
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- InstructGPT (Mar 2022), DPO (May 2023), ChatML-style templates
