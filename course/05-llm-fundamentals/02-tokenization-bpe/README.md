# Tokenization and byte-pair encoding

Module 05 · LLM Fundamentals · lesson 2 of 15

**Goal.** Implement BPE from scratch and compare with tiktoken on the same strings.

## Models read tokens, not words

Neural language models work on integer **tokens**. Whole-word vocabularies cannot handle new words; single characters make sequences too long. **Byte Pair Encoding** sits in between: start from characters (or bytes) and repeatedly merge the most frequent adjacent pair into a new symbol.

BPE began as a compression algorithm (Philip Gage, 1994). Sennrich, Haddow and Birch applied it to neural machine translation in August 2015 ("Neural Machine Translation of Rare Words with Subword Units"). GPT-2 (2019) used **byte-level** BPE, so any text, in any language, can be encoded with no unknown tokens. OpenAI released **tiktoken**, a fast BPE tokenizer for its models, in December 2022.

## Why it matters to an engineer

- API pricing and context limits are counted in tokens, not characters.
- Common English words are one token; rare words, code and many non-English scripts take more.
- Leading spaces are part of tokens (`" hello"` differs from `"hello"`).
- Numbers split unpredictably, which explains some arithmetic mistakes.

## Code

`bpe.py` trains byte-level BPE from scratch: count pairs, merge the most frequent, record the merge order, then encode new text by applying merges in that order. `decode(encode(text)) == text` for any Unicode input. The tests also load tiktoken's `gpt2` encoding and check the same properties on a production tokenizer: round trips, the leading-space behaviour and that frequent words compress well.

## Exercises

1. Train with 50 and 500 merges and compare compressed lengths.
2. Count tokens for the same sentence in English and in another language with tiktoken.

## Run it

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-tokenization-bpe
python bpe.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- BPE for NLP (Sennrich, 2015), tiktoken (Dec 2022)
