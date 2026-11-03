# Course syllabus and progress

Twenty-four modules, one concept per lesson. A lesson is listed here once it is committed; the module list is the plan.

Progress: **243 of 243 lessons**.

## Modules

| Module | Topic | Lessons done |
|---|---|---|
| 00 | [Orientation & Dev Environment](00-orientation/) | 5 / 5 |
| 01 | [SDLC & Planning Fundamentals](01-sdlc-planning/) | 6 / 6 |
| 02 | [Python for AI Engineering](02-python-for-ai/) | 7 / 7 |
| 03 | [Code Quality & Enterprise Project Structure](03-code-quality/) | 10 / 10 |
| 04 | [Layered Architecture & MVC](04-architecture-mvc/) | 7 / 7 |
| 05 | [LLM Fundamentals](05-llm-fundamentals/) | 15 / 15 |
| 06 | [Prompt Engineering](06-prompt-engineering/) | 8 / 8 |
| 07 | [Calling LLM APIs](07-llm-apis/) | 9 / 9 |
| 08 | [Building APIs with FastAPI](08-fastapi/) | 12 / 12 |
| 09 | [Embeddings & Vector Databases](09-embeddings-vectordb/) | 8 / 8 |
| 10 | [Retrieval-Augmented Generation](10-rag/) | 17 / 17 |
| 11 | [Agents & Tool Calling](11-agents/) | 12 / 12 |
| 12 | [Evaluation & Observability](12-evaluation-observability/) | 8 / 8 |
| 13 | [Fine-Tuning](13-fine-tuning/) | 10 / 10 |
| 14 | [LoRA, QLoRA & PEFT](14-lora-peft/) | 9 / 9 |
| 15 | [Image Generation](15-image-generation/) | 9 / 9 |
| 16 | [AuthN/AuthZ: OAuth2, OIDC & JWT](16-auth-oauth-jwt/) | 10 / 10 |
| 17 | [Microservices: Plan, Build, Test, Ship](17-microservices/) | 18 / 18 |
| 18 | [Architecture Design for an App Service](18-app-architecture/) | 6 / 6 |
| 19 | [System Design for AI Services](19-system-design/) | 12 / 12 |
| 20 | [Delivery & Project Management](20-delivery-management/) | 5 / 5 |
| 21 | [Deployment, MLOps & LLMOps](21-mlops-llmops/) | 10 / 10 |
| 22 | [Security & Responsible AI](22-security-responsible-ai/) | 8 / 8 |
| 23 | [Capstone: AI Support Platform](23-capstone/) | 22 / 22 |

## 00 · Orientation & Dev Environment

Set up the course repo, tooling and learning routine.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [How this course works](00-orientation/01-course-map/) | Git (2005), Markdown (2004) |
| 02 | [Python 3.12 + uv environment](00-orientation/02-dev-environment/) | uv first release (Feb 2024), Python 3.12 (Oct 2023) |
| 03 | [Git workflow for a learning repo](00-orientation/03-git-workflow/) | Git (2005), Conventional Commits 1.0 (2019) |
| 04 | [Notebooks vs scripts vs packages](00-orientation/04-notebooks-vs-scripts/) | Project Jupyter (2014) |
| 05 | [Lesson verification harness](00-orientation/05-verify-harness/) | GNU Make (1976), pytest (2010) |

## 01 · SDLC & Planning Fundamentals

Software lifecycle, requirements, design docs and estimation before any code.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [What is the SDLC?](01-sdlc-planning/01-what-is-sdlc/) | Waterfall paper (1970), Agile Manifesto (Feb 2001), DevOps (2009) |
| 02 | [Requirements and user stories](01-sdlc-planning/02-requirements-user-stories/) | User stories (XP, 1999), INVEST (2003), Gherkin/Cucumber (2008) |
| 03 | [Non-functional requirements and SLOs](01-sdlc-planning/03-nfr-slos/) | Google SRE book (2016) |
| 04 | [Design docs and ADRs](01-sdlc-planning/04-design-docs-adrs/) | ADRs (Nygard, Nov 2011) |
| 05 | [Estimation and forecasting](01-sdlc-planning/05-estimation/) | Planning poker (2002), Monte Carlo method (1940s) |
| 06 | [Risks, scope and milestones](01-sdlc-planning/06-risks-scope-milestones/) | MoSCoW (1994) |

## 02 · Python for AI Engineering

Modern Python used throughout AI services.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Modern Python features](02-python-for-ai/01-modern-python/) | Type hints (3.5, Sep 2015), dataclasses (3.7, 2018), match (3.10, 2021) |
| 02 | [Typing, Protocols and generics](02-python-for-ai/02-typing-protocols/) | Protocol (PEP 544, Python 3.8, Oct 2019) |
| 03 | [Data validation with Pydantic v2](02-python-for-ai/03-pydantic-validation/) | Pydantic v2.0 (Jun 30 2023) |
| 04 | [Async Python for I/O-bound work](02-python-for-ai/04-asyncio-basics/) | asyncio (2014), async/await (2015), TaskGroup (3.11, Oct 2022) |
| 05 | [NumPy vectors for ML](02-python-for-ai/05-numpy-vectors/) | NumPy (2006) |
| 06 | [Files, JSON and streaming data](02-python-for-ai/06-data-streaming/) | Generators (PEP 255, 2001), JSON Lines (2013) |
| 07 | [Errors and context managers](02-python-for-ai/07-errors-context-managers/) | with statement (PEP 343, 2006), ExceptionGroup (3.11, Oct 2022) |

## 03 · Code Quality & Enterprise Project Structure

The standard enterprise Python project: layout, quality gates, config and logging.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [src layout and pyproject.toml](03-code-quality/01-src-layout-packaging/) | PEP 517/518 (2015-16), PEP 621 (2021) |
| 02 | [Enterprise folder structure](03-code-quality/02-enterprise-folder-structure/) | Twelve-Factor App (2011) |
| 03 | [Linting and formatting with Ruff](03-code-quality/03-linting-formatting-ruff/) | Ruff first release (Aug 2022) |
| 04 | [Static typing with mypy](03-code-quality/04-static-typing-mypy/) | PEP 484 (2015), mypy 1.x (2023) |
| 05 | [Testing with pytest](03-code-quality/05-pytest-fundamentals/) | pytest (2010) |
| 06 | [Test design, fakes and coverage](03-code-quality/06-test-design-coverage/) | Test pyramid (Cohn, 2009) |
| 07 | [Property-based testing](03-code-quality/07-property-based-testing/) | QuickCheck (1999), Hypothesis (2013) |
| 08 | [Configuration and secrets](03-code-quality/08-configuration-management/) | Twelve-Factor config (2011), pydantic-settings 2.x (Jun 2023) |
| 09 | [Logging and structured logs](03-code-quality/09-structured-logging/) | logging module (Python 2.3, 2003), structlog (2013) |
| 10 | [Pre-commit hooks and the quality gate](03-code-quality/10-quality-gate-precommit/) | pre-commit (2014) |

## 04 · Layered Architecture & MVC

MVC and layered design on a small Ticket Triage service.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [MVC explained](04-architecture-mvc/01-mvc-explained/) | MVC (Reenskaug, 1979) |
| 02 | [MVC in web frameworks](04-architecture-mvc/02-mvc-web-frameworks/) | Rails (2004), Django (2005) |
| 03 | [Layered architecture](04-architecture-mvc/03-layered-architecture/) | Layered patterns (POSA, 1996) |
| 04 | [Repository and Unit of Work](04-architecture-mvc/04-repository-unit-of-work/) | PoEAA (Fowler, 2002) |
| 05 | [Dependency injection](04-architecture-mvc/05-dependency-injection/) | Inversion of Control article (Fowler, 2004) |
| 06 | [Ports and adapters / Clean Architecture](04-architecture-mvc/06-ports-adapters-clean/) | Hexagonal architecture (Cockburn, 2005), Clean Architecture (2012) |
| 07 | [Domain modelling (DDD-lite)](04-architecture-mvc/07-domain-modeling/) | Domain-Driven Design (Evans, 2003) |

## 05 · LLM Fundamentals

How language models work, from n-grams to a tiny GPT trained on CPU.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [What is a language model?](05-llm-fundamentals/01-language-models-ngram/) | Shannon n-gram text models (1948) |
| 02 | [Tokenization and byte-pair encoding](05-llm-fundamentals/02-tokenization-bpe/) | BPE for NLP (Sennrich, 2015), tiktoken (Dec 2022) |
| 03 | [Words to vectors](05-llm-fundamentals/03-embeddings-intro/) | word2vec (Jan 2013) |
| 04 | [A neural network in NumPy](05-llm-fundamentals/04-neural-net-numpy/) | Backpropagation (1986) |
| 05 | [Softmax, cross-entropy and perplexity](05-llm-fundamentals/05-softmax-crossentropy/) | Information theory (1948) |
| 06 | [PyTorch essentials](05-llm-fundamentals/06-pytorch-essentials/) | PyTorch public release (Jan 2017), 1.0 (Dec 2018) |
| 07 | [Attention from scratch](05-llm-fundamentals/07-attention-from-scratch/) | Bahdanau attention (2014), Attention Is All You Need (Jun 2017) |
| 08 | [Multi-head attention, masks and positions](05-llm-fundamentals/08-multihead-masking-positions/) | Sinusoidal positions (2017), RoPE (Apr 2021) |
| 09 | [The transformer block](05-llm-fundamentals/09-transformer-block/) | LayerNorm (2016), GPT-1 (2018), GPT-2 (Feb 2019) |
| 10 | [Train a tiny GPT on CPU](05-llm-fundamentals/10-tiny-gpt-training/) | Decoder-only transformer LM (GPT-2, 2019) |
| 11 | [Sampling and decoding](05-llm-fundamentals/11-sampling-decoding/) | Top-k (Fan et al., 2018), nucleus sampling (Apr 2019) |
| 12 | [KV cache and the context window](05-llm-fundamentals/12-kv-cache-context/) | Fast Transformer Decoding / MQA (Nov 2019) |
| 13 | [Pretrained models with Hugging Face](05-llm-fundamentals/13-hf-transformers-intro/) | transformers library (2018-19), SmolLM2 (Nov 2024) |
| 14 | [Scaling laws and memory math](05-llm-fundamentals/14-scaling-laws-memory/) | Scaling laws (Jan 2020), Chinchilla (Mar 2022) |
| 15 | [From base model to assistant](05-llm-fundamentals/15-base-to-assistant/) | InstructGPT (Mar 2022), DPO (May 2023), ChatML-style templates |

## 06 · Prompt Engineering

Prompting as engineering: templates, structure, testing and safety. All lessons run offline with fake or recorded LLM responses.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Anatomy of a prompt](06-prompt-engineering/01-prompt-anatomy/) | Chat Completions API (Mar 1 2023) |
| 02 | [Instructions and few-shot examples](06-prompt-engineering/02-few-shot-instructions/) | GPT-3 few-shot learning (May 2020) |
| 03 | [Reasoning prompts](06-prompt-engineering/03-reasoning-prompts/) | Chain-of-thought (Jan 2022), self-consistency (Mar 2022) |
| 04 | [Structured output prompts](06-prompt-engineering/04-structured-prompting/) | JSON mode (Nov 2023), Structured Outputs (Aug 6 2024) |
| 05 | [Prompt templates and versioning](06-prompt-engineering/05-prompt-templates/) | Jinja2 (2008) |
| 06 | [Prompts for enterprise tasks](06-prompt-engineering/06-enterprise-task-prompts/) | Instruction-tuned LLM APIs (2022-23) |
| 07 | [Prompt injection and defences](06-prompt-engineering/07-prompt-injection/) | Term coined Sep 2022, indirect injection (Feb 2023) |
| 08 | [Prompt testing and regression](06-prompt-engineering/08-prompt-regression-tests/) | Evals practice (OpenAI Evals, Mar 2023) |

## 07 · Calling LLM APIs

Production-grade LLM API clients with retries, streaming and provider abstraction. Real keys are optional; tests use fake servers.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Anatomy of an LLM API call](07-llm-apis/01-api-anatomy/) | Chat Completions API (Mar 2023) |
| 02 | [The OpenAI Python SDK](07-llm-apis/02-openai-sdk/) | openai-python 1.0 (Nov 6 2023) |
| 03 | [Streaming responses](07-llm-apis/03-streaming-sse/) | SSE in HTML5 (W3C, 2015) |
| 04 | [Tool and function calling](07-llm-apis/04-tool-calling-api/) | Function calling (Jun 13 2023) |
| 05 | [Structured outputs with Pydantic](07-llm-apis/05-structured-outputs-api/) | Structured Outputs (Aug 6 2024) |
| 06 | [Retries, timeouts and backoff](07-llm-apis/06-retries-timeouts/) | AWS backoff and jitter (Mar 2015), tenacity (2016) |
| 07 | [Token and cost accounting](07-llm-apis/07-token-cost-accounting/) | tiktoken (Dec 2022) |
| 08 | [Provider abstraction](07-llm-apis/08-provider-abstraction/) | Anthropic Messages API (2024), Ollama (2023) |
| 09 | [Caching LLM calls](07-llm-apis/09-llm-caching/) | Prompt caching in the OpenAI API (Oct 1 2024) |

## 08 · Building APIs with FastAPI

REST services around models: validation, DI, streaming, persistence, testing and API standards.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [REST and HTTP semantics](08-fastapi/01-rest-http-basics/) | REST (Fielding, 2000), RFC 9110 (Jun 2022) |
| 02 | [First FastAPI service](08-fastapi/02-fastapi-hello/) | FastAPI (Dec 2018), OpenAPI 3.0 (Jul 2017) |
| 03 | [Request and response models](08-fastapi/03-request-response-models/) | Pydantic v2 (Jun 2023) |
| 04 | [Dependency injection in FastAPI](08-fastapi/04-fastapi-dependencies/) | FastAPI Annotated dependencies (0.95, Mar 2023) |
| 05 | [An LLM-backed endpoint](08-fastapi/05-llm-endpoint/) | LLM client port (this course) |
| 06 | [Streaming endpoints](08-fastapi/06-streaming-endpoints/) | SSE (2015) |
| 07 | [Lifespan, background tasks, concurrency](08-fastapi/07-lifespan-background/) | FastAPI lifespan (0.93, Mar 2023) |
| 08 | [Persistence with SQLAlchemy 2.0](08-fastapi/08-sqlalchemy-persistence/) | SQLAlchemy 2.0 (Jan 26 2023) |
| 09 | [Database migrations with Alembic](08-fastapi/09-alembic-migrations/) | Alembic (2011) |
| 10 | [Errors, middleware and request IDs](08-fastapi/10-errors-middleware/) | RFC 9457 Problem Details (Jul 2023) |
| 11 | [Testing APIs](08-fastapi/11-api-testing/) | httpx (2019), Starlette TestClient (2018) |
| 12 | [API design standards](08-fastapi/12-api-design-standards/) | RFC 9457 (Jul 2023), OpenAPI 3.1 (Feb 2021) |

## 09 · Embeddings & Vector Databases

Semantic vectors and the databases that search them.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Sentence embeddings in practice](09-embeddings-vectordb/01-sentence-embeddings/) | Sentence-BERT (Aug 2019), all-MiniLM-L6-v2 on HF Hub (2022) |
| 02 | [Similarity and nearest neighbours](09-embeddings-vectordb/02-similarity-nearest-neighbors/) | Vector space model (1975) |
| 03 | [Approximate search: HNSW, IVF, PQ](09-embeddings-vectordb/03-ann-hnsw-faiss/) | HNSW (Mar 2016), FAISS (Feb 2017) |
| 04 | [Vector database basics with Chroma](09-embeddings-vectordb/04-chroma-basics/) | Chroma (Feb 2023) |
| 05 | [Qdrant and pgvector compared](09-embeddings-vectordb/05-qdrant-pgvector/) | Qdrant (2021), pgvector (2021) |
| 06 | [Choosing an embedding model](09-embeddings-vectordb/06-embedding-model-selection/) | MTEB (Oct 2022) |
| 07 | [Visualising embedding space](09-embeddings-vectordb/07-embedding-visualization/) | PCA (1901), t-SNE (2008) |
| 08 | [Semantic search service](09-embeddings-vectordb/08-semantic-search-service/) | Combines the lessons above |

## 10 · Retrieval-Augmented Generation

Complete RAG from ingestion to evaluation; the mini project is a Policy Q&A assistant.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [RAG: what and why](10-rag/01-rag-overview/) | RAG paper (Lewis et al., May 2020) |
| 02 | [Loading and parsing documents](10-rag/02-document-loading/) | pypdf (2014), BeautifulSoup (2004) |
| 03 | [Cleaning and metadata](10-rag/03-cleaning-metadata/) | Data-cleaning practice |
| 04 | [Chunking I: fixed windows](10-rag/04-chunking-fixed/) | tiktoken (Dec 2022) |
| 05 | [Chunking II: recursive and structure-aware](10-rag/05-chunking-structure/) | Recursive text splitters (LangChain, Oct 2022) |
| 06 | [Idempotent ingestion pipeline](10-rag/06-ingestion-pipeline/) | Idempotent pipelines (data-eng practice) |
| 07 | [Dense retrieval and MMR](10-rag/07-dense-retrieval-mmr/) | MMR (Carbonell and Goldstein, 1998), DPR (Apr 2020) |
| 08 | [Sparse retrieval with BM25](10-rag/08-bm25-sparse/) | BM25 / Okapi (1994) |
| 09 | [Hybrid search and RRF](10-rag/09-hybrid-rrf/) | Reciprocal Rank Fusion (2009) |
| 10 | [Query rewriting and HyDE](10-rag/10-query-transformation/) | HyDE (Dec 2022) |
| 11 | [Reranking with cross-encoders](10-rag/11-cross-encoder-rerank/) | BERT passage reranking (Jan 2019) |
| 12 | [Context assembly and citations](10-rag/12-prompt-assembly-citations/) | Lost in the Middle (Jul 2023) |
| 13 | [Contextual retrieval](10-rag/13-contextual-retrieval/) | Anthropic Contextual Retrieval (Sep 19 2024) |
| 14 | [RAG evaluation I: retrieval](10-rag/14-rag-eval-retrieval/) | nDCG (2002), MRR (TREC-8, 1999) |
| 15 | [RAG evaluation II: generation](10-rag/15-rag-eval-generation/) | LLM-as-a-judge (Jun 2023), RAGAS (Sep 2023) |
| 16 | [Advanced RAG patterns](10-rag/16-advanced-rag/) | GraphRAG (Apr 2024) |
| 17 | [Mini project: Policy Q&A service](10-rag/17-policy-qa-service/) | Combines the lessons above |

## 11 · Agents & Tool Calling

Agent loops, tools, memory and protocols, built without heavy frameworks first.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [What is an agent?](11-agents/01-what-is-an-agent/) | ReAct (Oct 2022), Building effective agents (Dec 19 2024) |
| 02 | [Tool schemas and registry](11-agents/02-tool-schemas-registry/) | JSON Schema 2020-12 (Dec 2020) |
| 03 | [The agent loop from scratch](11-agents/03-agent-loop/) | ReAct (Oct 2022) |
| 04 | [Safe tool execution](11-agents/04-safe-tool-execution/) | OWASP LLM Top 10 v1.0 (Aug 2023) |
| 05 | [Planning and decomposition](11-agents/05-planning-decomposition/) | Plan-and-Solve prompting (May 2023) |
| 06 | [Agent memory](11-agents/06-agent-memory/) | Generative Agents (Apr 2023) |
| 07 | [Reflection and guardrails](11-agents/07-reflection-guardrails/) | Reflexion (Mar 2023) |
| 08 | [Workflow patterns](11-agents/08-workflow-patterns/) | Building effective agents (Dec 19 2024) |
| 09 | [Model Context Protocol concepts](11-agents/09-mcp-concepts/) | MCP announced (Nov 25 2024) |
| 10 | [Build an MCP server](11-agents/10-mcp-server/) | MCP Python SDK (Nov 2024) |
| 11 | [State machines and graph orchestration](11-agents/11-graph-orchestration/) | LangGraph (Jan 2024) |
| 12 | [Mini project: IT helpdesk agent](11-agents/12-helpdesk-agent/) | Combines the lessons above |

## 12 · Evaluation & Observability

Measure quality offline and watch the system online.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Why LLM evaluation is hard](12-evaluation-observability/01-why-eval-hard/) | BLEU (2002), ROUGE (2004), MMLU (Sep 2020), HELM (Nov 2022) |
| 02 | [Golden datasets and an eval harness](12-evaluation-observability/02-golden-datasets-harness/) | Evals practice |
| 03 | [Metrics and scorers](12-evaluation-observability/03-metrics-scorers/) | F1 and EM (SQuAD, 2016) |
| 04 | [LLM-as-a-judge](12-evaluation-observability/04-llm-as-judge/) | MT-Bench and LLM-as-a-judge (Jun 2023) |
| 05 | [Eval gating in CI](12-evaluation-observability/05-eval-ci-gating/) | Continuous integration (2000s) |
| 06 | [Tracing with OpenTelemetry](12-evaluation-observability/06-tracing-otel/) | OpenTelemetry (May 2019) |
| 07 | [Metrics with Prometheus](12-evaluation-observability/07-metrics-prometheus/) | Prometheus (2012, public 2015) |
| 08 | [Feedback loops, A/B tests and drift](12-evaluation-observability/08-online-feedback-drift/) | A/B testing practice, PSI drift metric |

## 13 · Fine-Tuning

Adapting models to tasks; everything runs on CPU with tiny models and tiny datasets.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Fine-tune, prompt or RAG?](13-fine-tuning/01-finetune-or-not/) | ULMFiT (Jan 2018), BERT (Oct 2018) |
| 02 | [Dataset design for SFT](13-fine-tuning/02-sft-dataset-design/) | Self-Instruct (Dec 2022), Alpaca (Mar 2023) |
| 03 | [Chat templates and loss masking](13-fine-tuning/03-chat-templates-masking/) | Chat templates in transformers (Oct 2023) |
| 04 | [Training loop mechanics](13-fine-tuning/04-training-loop-mechanics/) | AdamW (Nov 2017), mixed precision (Oct 2017) |
| 05 | [Fine-tune a text classifier](13-fine-tuning/05-finetune-encoder-classifier/) | DistilBERT (Oct 2019) |
| 06 | [SFT of a small causal LM with TRL](13-fine-tuning/06-sft-small-llm/) | TRL (2020), SmolLM2 (Nov 2024) |
| 07 | [Hyperparameters, overfitting and forgetting](13-fine-tuning/07-overfitting-forgetting/) | Elastic Weight Consolidation (Dec 2016) |
| 08 | [Evaluating a fine-tuned model](13-fine-tuning/08-evaluating-finetuned/) | Evaluation practice |
| 09 | [Preference tuning and DPO](13-fine-tuning/09-preference-dpo/) | DPO (May 2023) |
| 10 | [Managed fine-tuning APIs and data formats](13-fine-tuning/10-managed-finetuning-formats/) | OpenAI fine-tuning for gpt-3.5-turbo (Aug 2023) |

## 14 · LoRA, QLoRA & PEFT

Parameter-efficient tuning; QLoRA is explained and dry-run because 4-bit training needs a GPU.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Why parameter-efficient tuning](14-lora-peft/01-why-peft/) | Adapters (Houlsby et al., Feb 2019) |
| 02 | [LoRA from scratch](14-lora-peft/02-lora-from-scratch/) | LoRA (Jun 17 2021) |
| 03 | [LoRA with Hugging Face PEFT](14-lora-peft/03-lora-with-peft/) | PEFT library (Jan 2023) |
| 04 | [Train a LoRA adapter on CPU](14-lora-peft/04-train-lora-cpu/) | LoRA (2021), SmolLM2 (Nov 2024) |
| 05 | [Save, load and merge adapters](14-lora-peft/05-adapter-merge-serve/) | safetensors (Sep 2022) |
| 06 | [Quantization basics](14-lora-peft/06-quantization-basics/) | LLM.int8 (Aug 2022), GPTQ (Oct 2022), AWQ (Jun 2023), GGUF (Aug 2023) |
| 07 | [QLoRA explained and dry-run](14-lora-peft/07-qlora/) | QLoRA (May 23 2023) |
| 08 | [Other PEFT methods](14-lora-peft/08-other-peft-methods/) | Prefix tuning (Jan 2021), prompt tuning (Apr 2021), IA3 (May 2022), DoRA (Feb 2024) |
| 09 | [Adapter evaluation and deployment checklist](14-lora-peft/09-adapter-eval-deploy/) | Practice |

## 15 · Image Generation

Diffusion models explained, trained tiny on CPU, and used through diffusers with small or random-weight pipelines.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Map of generative models](15-image-generation/01-generative-models-map/) | GAN (Jun 2014), VAE (Dec 2013) |
| 02 | [Diffusion intuition](15-image-generation/02-diffusion-intuition/) | DDPM (Jun 2020), Sohl-Dickstein (Mar 2015) |
| 03 | [Train a tiny DDPM on CPU](15-image-generation/03-tiny-ddpm-train/) | DDPM (Jun 2020), U-Net (May 2015) |
| 04 | [Samplers: DDPM vs DDIM](15-image-generation/04-ddim-sampling/) | DDIM (Oct 2020) |
| 05 | [Conditioning and guidance](15-image-generation/05-classifier-free-guidance/) | Classifier-free guidance (Dec 2021 workshop, arXiv Jul 2022) |
| 06 | [Latent diffusion and Stable Diffusion](15-image-generation/06-latent-diffusion-sd/) | CLIP (Jan 2021), Latent Diffusion (Dec 2021), Stable Diffusion release (Aug 22 2022) |
| 07 | [Diffusers pipelines](15-image-generation/07-diffusers-pipelines/) | diffusers (May 2022), SD-Turbo (Nov 2023) |
| 08 | [Adapting image models](15-image-generation/08-adapting-image-models/) | ControlNet (Feb 2023) |
| 09 | [Image generation as a service](15-image-generation/09-image-gen-service/) | C2PA (2021) |

## 16 · AuthN/AuthZ: OAuth2, OIDC & JWT

Identity and access for AI services, with a local mini identity provider so everything runs offline.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Authentication vs authorization](16-auth-oauth-jwt/01-authn-vs-authz/) | RBAC (ANSI standard, 2004), STRIDE (1999) |
| 02 | [Passwords done right](16-auth-oauth-jwt/02-password-hashing/) | Argon2 (PHC winner, 2015), RFC 9106 (Sep 2021) |
| 03 | [JWT anatomy and pitfalls](16-auth-oauth-jwt/03-jwt-anatomy/) | JWT RFC 7519 (May 2015), JWT BCP RFC 8725 (Feb 2020) |
| 04 | [The OAuth 2.0 framework](16-auth-oauth-jwt/04-oauth2-framework/) | OAuth 2.0 RFC 6749 and RFC 6750 (Oct 2012) |
| 05 | [Authorization Code flow with PKCE](16-auth-oauth-jwt/05-auth-code-pkce/) | PKCE RFC 7636 (Sep 2015) |
| 06 | [Build a mini authorization server](16-auth-oauth-jwt/06-mini-auth-server/) | Authlib (2017) |
| 07 | [OpenID Connect and ID tokens](16-auth-oauth-jwt/07-oidc-id-tokens/) | OIDC Core 1.0 (Feb 2014), JWK RFC 7517 (May 2015) |
| 08 | [Protect FastAPI endpoints](16-auth-oauth-jwt/08-protect-fastapi/) | FastAPI security utilities (2019) |
| 09 | [RBAC, ABAC and multi-tenancy](16-auth-oauth-jwt/09-authorization-models/) | RBAC (2004), ABAC (NIST, 2014), OPA (2016) |
| 10 | [Service-to-service and tool auth](16-auth-oauth-jwt/10-service-auth/) | RFC 8693 (Jan 2020), RFC 8705 (Feb 2020) |

## 17 · Microservices: Plan, Build, Test, Ship

An AI Support Platform of small services, planned, built, tested and containerised. Containers cannot run on this box, so images are linted and services run natively.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Monolith vs microservices](17-microservices/01-monolith-vs-microservices/) | Microservices article (Fowler and Lewis, Mar 2014) |
| 02 | [Decomposition and bounded contexts](17-microservices/02-bounded-contexts/) | DDD (2003), Event Storming (2013) |
| 03 | [Planning the platform](17-microservices/03-platform-planning/) | Service catalog practice |
| 04 | [API-first with OpenAPI](17-microservices/04-api-first-openapi/) | OpenAPI 3.1 (Feb 2021) |
| 05 | [Service 1: API gateway](17-microservices/05-gateway-service/) | API Gateway pattern (2014) |
| 06 | [Service 2: Ticket service](17-microservices/06-ticket-service/) | Database per service (2014) |
| 07 | [Service 3: AI triage service](17-microservices/07-triage-service/) | LLM port (this course) |
| 08 | [Synchronous calls and circuit breakers](17-microservices/08-sync-communication/) | Circuit Breaker (Nygard, 2007; Fowler, 2014) |
| 09 | [Asynchronous messaging and events](17-microservices/09-async-messaging/) | RabbitMQ (2007), Kafka (2011), Redis Streams (Oct 2018) |
| 10 | [Data ownership, sagas and outbox](17-microservices/10-data-ownership-sagas/) | Sagas (1987), Microservices Patterns (2018) |
| 11 | [Idempotency and delivery guarantees](17-microservices/11-idempotency-delivery/) | Idempotency keys (Stripe API, 2015) |
| 12 | [Configuration, discovery and 12-factor](17-microservices/12-config-discovery-12factor/) | Twelve-Factor App (2011) |
| 13 | [Testing microservices I: unit and component](17-microservices/13-testing-unit-component/) | Test pyramid (2009) |
| 14 | [Testing II: contract tests](17-microservices/14-testing-contracts/) | Pact (2013), OpenAPI 3.1 (2021) |
| 15 | [Testing III: integration and end-to-end](17-microservices/15-testing-integration-e2e/) | Practice |
| 16 | [Containerising with Docker](17-microservices/16-dockerfile-best-practices/) | Docker (Mar 2013), multi-stage builds (May 2017) |
| 17 | [Docker Compose for the platform](17-microservices/17-docker-compose-platform/) | Compose Specification (Apr 2020) |
| 18 | [CI/CD with GitHub Actions](17-microservices/18-ci-cd-github-actions/) | GitHub Actions (GA Nov 2019) |

## 18 · Architecture Design for an App Service

Designing and documenting an application service architecture.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Architecture drivers and quality attributes](18-app-architecture/01-quality-attributes/) | ISO/IEC 25010 (2011), ATAM (SEI, 2000) |
| 02 | [Documenting with C4 and arc42](18-app-architecture/02-documenting-c4-arc42/) | C4 model (Brown), arc42 (2005), Mermaid (2014) |
| 03 | [Architecture styles compared](18-app-architecture/03-architecture-styles/) | Architecture style literature (2000s) |
| 04 | [Integration and API styles](18-app-architecture/04-integration-styles/) | gRPC open source (Feb 2015), GraphQL (Sep 2015) |
| 05 | [Data architecture](18-app-architecture/05-data-architecture/) | pgvector (2021) |
| 06 | [Review, fitness functions and evolution](18-app-architecture/06-architecture-evolution/) | Building Evolutionary Architectures (2017) |

## 19 · System Design for AI Services

Scalability, caching, queues and limits applied to LLM services, with simulations and tests.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Design method and back-of-envelope maths](19-system-design/01-design-method-estimation/) | Latency numbers (Dean, 2009) |
| 02 | [Capacity planning for LLM serving](19-system-design/02-llm-capacity-planning/) | Little's Law (1961) |
| 03 | [Scalability and load balancing](19-system-design/03-scalability-load-balancing/) | Consistent hashing (Karger, 1997) |
| 04 | [Caching I: strategies](19-system-design/04-caching-strategies/) | Redis (2009) |
| 05 | [Caching II: semantic cache](19-system-design/05-semantic-cache/) | GPTCache (Mar 2023) |
| 06 | [Rate limiting](19-system-design/06-rate-limiting/) | Token bucket (1980s) |
| 07 | [Queues and worker pools](19-system-design/07-queues-workers/) | Celery (2009), RQ (2012) |
| 08 | [Batching and continuous batching](19-system-design/08-batching-inference/) | Orca (Jul 2022), vLLM and PagedAttention (2023) |
| 09 | [Streaming at scale](19-system-design/09-streaming-at-scale/) | WebSocket RFC 6455 (Dec 2011) |
| 10 | [Reliability patterns](19-system-design/10-reliability-patterns/) | SRE practices (2016) |
| 11 | [Partitioning, replication and consistency](19-system-design/11-partitioning-consistency/) | CAP (2000/2002), PACELC (2012) |
| 12 | [Design walkthrough: enterprise assistant](19-system-design/12-design-enterprise-assistant/) | Combines the module |

## 20 · Delivery & Project Management

Running the work: agile practice, roadmaps, branching, releases and metrics.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Agile in practice: Scrum and Kanban](20-delivery-management/01-agile-scrum-kanban/) | Scrum Guide (2010), Kanban (Anderson, 2010) |
| 02 | [Roadmaps, OKRs and prioritisation](20-delivery-management/02-roadmaps-okrs/) | RICE (Intercom, 2016), OKR book (2018) |
| 03 | [Branching, code review and CODEOWNERS](20-delivery-management/03-branching-code-review/) | GitFlow (Jan 2010), CODEOWNERS (2017) |
| 04 | [Release management and SemVer](20-delivery-management/04-release-management/) | SemVer 2.0.0 (2013) |
| 05 | [Delivery metrics and postmortems](20-delivery-management/05-delivery-metrics-postmortems/) | Accelerate / DORA (Mar 2018), blameless postmortems (2012) |

## 21 · Deployment, MLOps & LLMOps

Packaging, serving, releasing and monitoring models and prompts.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [The ML and LLM lifecycle](21-mlops-llmops/01-mlops-lifecycle/) | Hidden Technical Debt in ML Systems (Dec 2015) |
| 02 | [Experiment tracking with MLflow](21-mlops-llmops/02-mlflow-tracking/) | MLflow (Jun 2018) |
| 03 | [Model and prompt registry](21-mlops-llmops/03-model-prompt-registry/) | MLflow Model Registry (2019) |
| 04 | [Export and serve with ONNX](21-mlops-llmops/04-onnx-export-serve/) | ONNX (Sep 2017) |
| 05 | [Serving LLMs](21-mlops-llmops/05-serving-llms/) | llama.cpp (Mar 2023), vLLM (2023), Ollama (2023) |
| 06 | [Deployment strategies](21-mlops-llmops/06-deployment-strategies/) | Continuous Delivery (2010) |
| 07 | [Kubernetes essentials](21-mlops-llmops/07-kubernetes-essentials/) | Kubernetes (Jun 2014) |
| 08 | [Environments, IaC and secrets](21-mlops-llmops/08-iac-environments/) | Terraform (2014), Kustomize (2018) |
| 09 | [Build an LLM gateway](21-mlops-llmops/09-llm-gateway/) | LiteLLM (2023) |
| 10 | [Production monitoring and alerts](21-mlops-llmops/10-production-monitoring/) | Prometheus alerting (2015) |

## 22 · Security & Responsible AI

Threat modelling, abuse defences and responsible AI practice.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Threat modelling AI applications](22-security-responsible-ai/01-threat-modeling/) | STRIDE (1999), OWASP LLM Top 10 v1.0 (Aug 2023), 2025 edition (Nov 18 2024) |
| 02 | [Prompt injection: defence in depth](22-security-responsible-ai/02-injection-defence-in-depth/) | Indirect prompt injection (Feb 2023) |
| 03 | [PII, privacy and retention](22-security-responsible-ai/03-pii-privacy/) | GDPR in force (May 2018), Presidio (2019-20) |
| 04 | [Secrets and supply chain](22-security-responsible-ai/04-secrets-supply-chain/) | pip-audit (Sep 2021), CycloneDX (2017) |
| 05 | [Output safety and guardrails](22-security-responsible-ai/05-output-safety-guardrails/) | Moderation APIs (2022-23) |
| 06 | [Bias and hallucination evaluation](22-security-responsible-ai/06-bias-hallucination/) | Gender Shades (Feb 2018), TruthfulQA (Sep 2021) |
| 07 | [Responsible AI documentation](22-security-responsible-ai/07-responsible-ai-docs/) | Model Cards (Oct 2018), Datasheets (Mar 2018), NIST AI RMF 1.0 (Jan 2023), EU AI Act in force (Aug 1 2024) |
| 08 | [Red teaming and security testing](22-security-responsible-ai/08-red-teaming/) | MITRE ATLAS (2021) |

## 23 · Capstone: AI Support Platform

One product built over 22 days with every practice from the course: RAG answers with citations, agent tools, auth, tests, containers, CI and runbooks.

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Kickoff: charter and requirements](23-capstone/lessons/01-capstone-kickoff/) | Agile Manifesto (2001), ADRs (2011) |
| 02 | [Architecture and ADRs](23-capstone/lessons/02-capstone-architecture/) | C4, ADRs (2011) |
| 03 | [Scaffold and quality gates](23-capstone/lessons/03-capstone-scaffold/) | Layout and tooling (this course) |
| 04 | [Domain model and persistence](23-capstone/lessons/04-capstone-domain-persistence/) | SQLAlchemy 2.0 (2023) |
| 05 | [Authentication and authorization](23-capstone/lessons/05-capstone-auth/) | OIDC, JWT (2014-15) |
| 06 | [Document ingestion service](23-capstone/lessons/06-capstone-ingestion/) | RAG ingestion (this course) |
| 07 | [Hybrid retrieval and reranking](23-capstone/lessons/07-capstone-retrieval/) | Hybrid search, RRF (2009) |
| 08 | [LLM gateway module](23-capstone/lessons/08-capstone-llm-gateway/) | LLM client (this course) |
| 09 | [Q&A API with citations and streaming](23-capstone/lessons/09-capstone-qa-api/) | SSE (2015) |
| 10 | [Agent tools for ticketing](23-capstone/lessons/10-capstone-agent-tools/) | Tool calling, MCP (2024) |
| 11 | [Evaluation suite and CI gate](23-capstone/lessons/11-capstone-evals/) | Evals (this course) |
| 12 | [Observability](23-capstone/lessons/12-capstone-observability/) | OpenTelemetry, Prometheus (2019, 2015) |
| 13 | [Rate limits, caching and queues](23-capstone/lessons/13-capstone-limits-cache-queue/) | System design patterns (this course) |
| 14 | [Security hardening](23-capstone/lessons/14-capstone-security/) | OWASP LLM Top 10 (2023-2025) |
| 15 | [LoRA intent router](23-capstone/lessons/15-capstone-lora-router/) | LoRA, PEFT (2021, 2023) |
| 16 | [Web UI: the MVC view](23-capstone/lessons/16-capstone-web-ui/) | Jinja2 (2008) |
| 17 | [Containers for the platform](23-capstone/lessons/17-capstone-docker/) | Docker (2013), Compose Spec (2020) |
| 18 | [CI/CD pipeline](23-capstone/lessons/18-capstone-cicd/) | GitHub Actions (2019) |
| 19 | [Load testing and tuning](23-capstone/lessons/19-capstone-load-test/) | Locust (2011+) |
| 20 | [Kubernetes manifests and runbook](23-capstone/lessons/20-capstone-k8s-runbook/) | Kubernetes (2014) |
| 21 | [Release v1.0 and demo](23-capstone/lessons/21-capstone-release/) | SemVer 2.0.0 (2013) |
| 22 | [Documentation, retrospective and next steps](23-capstone/lessons/22-capstone-docs-retro/) | Practice |
