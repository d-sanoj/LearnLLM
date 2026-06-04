# Chat templates and loss masking

Module 13 · Fine-Tuning · lesson 3 of 10

**Goal.** Tokenise chat examples and mask prompt tokens so loss is computed on answers only.

## What the model actually sees

A chat model is trained on conversations rendered into one token sequence with special markers. SmolLM2-Instruct uses the ChatML style:

```text
<|im_start|>system
You are a helpful AI assistant ...<|im_end|>
<|im_start|>user
Hi<|im_end|>
<|im_start|>assistant
Hello!<|im_end|>
```

The template lives in the tokenizer (`tokenizer.chat_template`, a Jinja template; Hugging Face added chat templates to tokenizers in late 2023). Always render with `apply_chat_template` rather than hand-building strings: a template mismatch between training and inference silently degrades quality.

**Loss masking.** In SFT we want the model to learn to produce *answers*, not to predict the user's words. Labels for prompt tokens are set to `-100` (ignored by PyTorch's cross-entropy), so loss is computed only on assistant tokens, including the end-of-turn marker so the model learns to stop.

A robust way to find the boundary: render the conversation up to the generation prompt (`add_generation_prompt=True`), tokenise it, and check it is a **prefix** of the full tokenised conversation. Everything after that prefix is the answer.

## Code

`masking.py` builds `input_ids` and `labels` for single- and multi-turn conversations with any tokenizer that has a chat template, masking all non-assistant tokens. Tests use a tiny character-level stand-in tokenizer (always available) and, when it is in your local Hugging Face cache, the real SmolLM2-135M-Instruct tokenizer.

## Exercises

1. Decode only the unmasked tokens of an example and confirm it is exactly the assistant replies.
2. Measure what share of tokens are trained on in your dataset from lesson 2.

## Run it

```bash
cd course/13-fine-tuning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-chat-templates-masking
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Chat templates in transformers (Oct 2023)

## See also

Compare with your Day 5 chatbot notebook (`Notebooks/day5.ipynb`).
