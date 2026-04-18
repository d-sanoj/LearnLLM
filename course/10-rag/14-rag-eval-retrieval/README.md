# RAG evaluation I: retrieval

Module 10 · Retrieval-Augmented Generation · lesson 14 of 17

**Goal.** recall@k, MRR and nDCG against a labelled golden set.

## Measure retrieval before tuning anything

Every change in this module (chunk size, hybrid weights, reranking) needs a number to justify it. A **golden set** is a list of realistic questions, each labelled with the chunk or document IDs that contain the answer. Fifty well-chosen questions beat a thousand synthetic ones; include easy lookups, paraphrases, identifier queries and questions with *no* answer.
