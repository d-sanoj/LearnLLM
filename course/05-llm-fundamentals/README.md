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
