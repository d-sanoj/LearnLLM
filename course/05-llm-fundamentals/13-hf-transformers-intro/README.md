# Pretrained models with Hugging Face

Module 05 · LLM Fundamentals · lesson 13 of 15

**Goal.** Load a small pretrained causal LM on CPU, tokenize, generate, inspect logits.

## Using a real pretrained model

Hugging Face's **transformers** library (first released as `pytorch-pretrained-bert` in late 2018, renamed in 2019) gives one API to thousands of pretrained models on the Hugging Face Hub. Version **5.0** (January 2026) is a major release; this module pins the 5.x version available on the lesson's date, and the code uses the 5.x spelling (`dtype=` rather than the older `torch_dtype=`).

## The three objects

- **Tokenizer**: text ↔ token ids, plus special tokens and chat templates.
- **Model**: `AutoModelForCausalLM.from_pretrained(name)` downloads config and weights (safetensors) and returns a PyTorch module. Calling it returns **logits** of shape (batch, sequence, vocabulary).
- **`generate()`**: the decoding loop from earlier lessons (greedy, sampling, top-k/top-p) with a KV cache, implemented for you.

## The model used here

**SmolLM2-135M** (Hugging Face, November 2024) is a 135-million-parameter base model built on the Llama architecture (RoPE, RMSNorm, SwiGLU, grouped-query attention), small enough to run on a CPU in seconds. It is a *base* model: it continues text rather than following instructions (see the last lesson of this module).

The first run downloads about 270 MB to the Hugging Face cache (`~/.cache/huggingface`). Later runs are offline-friendly.

## Code

`hf_generate.py` loads the tokenizer and model once (`lru_cache`), and provides `generate(prompt)` (greedy by default), `next_token_distribution(prompt, k)` returning the top-k next tokens with probabilities, and `count_parameters()`. Tests check the tokenizer round trip, the logits shape against the vocabulary size, that greedy decoding is deterministic, that " Paris" is among the five most likely continuations of "The capital of France is", and the parameter count.

## Exercises

1. Compare greedy output with `do_sample=True, temperature=0.8`.
2. Print the tokens of a sentence in another language and count them.

## Run it

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 13-hf-transformers-intro
python hf_generate.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- transformers library (2018-19), SmolLM2 (Nov 2024)
- Care: SmolLM2 is Nov 2024. transformers 5.0 shipped Jan 26 2026: code targets the 5.x API pinned for the day.
