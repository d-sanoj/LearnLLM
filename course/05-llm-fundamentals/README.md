# 05 · LLM Fundamentals

How language models work, from n-grams to a tiny GPT trained on CPU.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-02-18T15:47:37Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [What is a language model?](01-language-models-ngram/) | Shannon n-gram text models (1948) |
| 02 | [Tokenization and byte-pair encoding](02-tokenization-bpe/) | BPE for NLP (Sennrich, 2015), tiktoken (Dec 2022) |
| 03 | [Words to vectors](03-embeddings-intro/) | word2vec (Jan 2013) |
| 04 | [A neural network in NumPy](04-neural-net-numpy/) | Backpropagation (1986) |
| 05 | [Softmax, cross-entropy and perplexity](05-softmax-crossentropy/) | Information theory (1948) |
| 06 | [PyTorch essentials](06-pytorch-essentials/) | PyTorch public release (Jan 2017), 1.0 (Dec 2018) |
| 07 | [Attention from scratch](07-attention-from-scratch/) | Bahdanau attention (2014), Attention Is All You Need (Jun 2017) |
| 08 | [Multi-head attention, masks and positions](08-multihead-masking-positions/) | Sinusoidal positions (2017), RoPE (Apr 2021) |
| 09 | [The transformer block](09-transformer-block/) | LayerNorm (2016), GPT-1 (2018), GPT-2 (Feb 2019) |
| 10 | [Train a tiny GPT on CPU](10-tiny-gpt-training/) | Decoder-only transformer LM (GPT-2, 2019) |
| 11 | [Sampling and decoding](11-sampling-decoding/) | Top-k (Fan et al., 2018), nucleus sampling (Apr 2019) |
| 12 | [KV cache and the context window](12-kv-cache-context/) | Fast Transformer Decoding / MQA (Nov 2019) |
| 13 | [Pretrained models with Hugging Face](13-hf-transformers-intro/) | transformers library (2018-19), SmolLM2 (Nov 2024) |
| 14 | [Scaling laws and memory math](14-scaling-laws-memory/) | Scaling laws (Jan 2020), Chinchilla (Mar 2022) |
| 15 | [From base model to assistant](15-base-to-assistant/) | InstructGPT (Mar 2022), DPO (May 2023), ChatML-style templates |
