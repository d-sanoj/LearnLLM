# 10 · Retrieval-Augmented Generation

Complete RAG from ingestion to evaluation; the mini project is a Policy Q&A assistant.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-04-15T18:36:31Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [RAG: what and why](01-rag-overview/) | RAG paper (Lewis et al., May 2020) |
| 02 | [Loading and parsing documents](02-document-loading/) | pypdf (2014), BeautifulSoup (2004) |
| 03 | [Cleaning and metadata](03-cleaning-metadata/) | Data-cleaning practice |
| 04 | [Chunking I: fixed windows](04-chunking-fixed/) | tiktoken (Dec 2022) |
| 05 | [Chunking II: recursive and structure-aware](05-chunking-structure/) | Recursive text splitters (LangChain, Oct 2022) |
| 06 | [Idempotent ingestion pipeline](06-ingestion-pipeline/) | Idempotent pipelines (data-eng practice) |
| 07 | [Dense retrieval and MMR](07-dense-retrieval-mmr/) | MMR (Carbonell and Goldstein, 1998), DPR (Apr 2020) |
| 08 | [Sparse retrieval with BM25](08-bm25-sparse/) | BM25 / Okapi (1994) |
| 09 | [Hybrid search and RRF](09-hybrid-rrf/) | Reciprocal Rank Fusion (2009) |
| 10 | [Query rewriting and HyDE](10-query-transformation/) | HyDE (Dec 2022) |
| 11 | [Reranking with cross-encoders](11-cross-encoder-rerank/) | BERT passage reranking (Jan 2019) |
| 12 | [Context assembly and citations](12-prompt-assembly-citations/) | Lost in the Middle (Jul 2023) |
| 13 | [Contextual retrieval](13-contextual-retrieval/) | Anthropic Contextual Retrieval (Sep 19 2024) |
| 14 | [RAG evaluation I: retrieval](14-rag-eval-retrieval/) | nDCG (2002), MRR (TREC-8, 1999) |
| 15 | [RAG evaluation II: generation](15-rag-eval-generation/) | LLM-as-a-judge (Jun 2023), RAGAS (Sep 2023) |
| 16 | [Advanced RAG patterns](16-advanced-rag/) | GraphRAG (Apr 2024) |
| 17 | [Mini project: Policy Q&A service](17-policy-qa-service/) | Combines the lessons above |
