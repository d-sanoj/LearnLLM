# Glossary

Terms in the order of the alphabet, each linked to the lesson that introduces it.

| Term | Meaning | Introduced in |
|---|---|---|
| (IA)³ | Learned rescaling vectors for activations | [14.08](14-lora-peft/08-other-peft-methods/) |
| 409 Conflict | Status for a request that conflicts with the resource's current state | [17.06](17-microservices/06-ticket-service/) |
| 429 Too Many Requests | HTTP status for rate-limited requests | [19.06](19-system-design/06-rate-limiting/) |
| 502 Bad Gateway | A status meaning the server's upstream dependency failed | [08.05](08-fastapi/05-llm-endpoint/) |
| A/B test | Comparing variants on randomly split traffic | [12.08](12-evaluation-observability/08-online-feedback-drift/) |
| ABAC | Attribute-based access control | [16.09](16-auth-oauth-jwt/09-authorization-models/) |
| Absmax scaling | Scaling by the largest absolute value so it maps to the top integer | [14.06](14-lora-peft/06-quantization-basics/) |
| Acceptance criteria | Conditions a story must satisfy, ideally as Given/When/Then scenarios | [01.02](01-sdlc-planning/02-requirements-user-stories/) |
| ACL | Access control list: who may see a document | [10.03](10-rag/03-cleaning-metadata/) |
| Actor claim (act) | Identifies the party acting on behalf of the subject | [16.10](16-auth-oauth-jwt/10-service-auth/) |
| AdamW | Adam optimiser with decoupled weight decay | [13.04](13-fine-tuning/04-training-loop-mechanics/) |
| Adapter | An implementation of a port for a specific technology | [04.06](04-architecture-mvc/06-ports-adapters-clean/) |
| Adapter checkpoint | The saved LoRA weights and config, without the base model | [14.04](14-lora-peft/04-train-lora-cpu/) |
| ADR | Architecture Decision Record: a short document capturing one decision and its context | [01.04](01-sdlc-planning/04-design-docs-adrs/) |
| Agent | A system where the model chooses its next actions in a loop | [11.01](11-agents/01-what-is-an-agent/) |
| Aggregate | A cluster of objects changed only through one root | [04.07](04-architecture-mvc/07-domain-modeling/) |
| Alert rule | Condition evaluated over metrics that fires a notification | [21.10](21-mlops-llmops/10-production-monitoring/) |
| Algorithm confusion | Tricking a verifier into using the wrong algorithm or key | [16.03](16-auth-oauth-jwt/03-jwt-anatomy/) |
| Alias | Movable name such as champion pointing to one version | [21.03](21-mlops-llmops/03-model-prompt-registry/) |
| Ancestral sampling | Running the learned reverse chain step by step with fresh noise | [15.03](15-image-generation/03-tiny-ddpm-train/) |
| ANN | Approximate nearest-neighbour search: faster, slightly less accurate | [09.03](09-embeddings-vectordb/03-ann-hnsw-faiss/) |
| Annotated tag | Git tag with a message, author and date, used for releases | [23.21](23-capstone/lessons/21-capstone-release/) |
| API gateway | Single entry point that routes and aggregates calls to services | [17.05](17-microservices/05-gateway-service/) |
| API-first | Designing and agreeing the API contract before implementation | [17.04](17-microservices/04-api-first-openapi/) |
| App factory | A function that builds a configured FastAPI app, easing testing | [09.08](09-embeddings-vectordb/08-semantic-search-service/) |
| Approval gate | Condition that must hold before promotion | [21.03](21-mlops-llmops/03-model-prompt-registry/) |
| arc42 | Template for architecture documentation | [18.02](18-app-architecture/02-documenting-c4-arc42/) |
| Architecture style | Recurring high-level structure such as layered or event-driven | [18.03](18-app-architecture/03-architecture-styles/) |
| Argon2id | Memory-hard password hashing function, RFC 9106 | [16.02](16-auth-oauth-jwt/02-password-hashing/) |
| Artifact | A concrete output of a phase (document, test report, runbook) | [01.01](01-sdlc-planning/01-what-is-sdlc/) |
| ASGI | Asynchronous Server Gateway Interface: the Python standard between async servers and apps | [08.02](08-fastapi/02-fastapi-hello/) |
| ASGITransport | httpx transport that calls an ASGI app in-process | [17.13](17-microservices/13-testing-unit-component/) |
| Async job API | Submit-then-poll interface for long-running work | [15.09](15-image-generation/09-image-gen-service/) |
| At-least-once delivery | Every message is delivered, possibly more than once | [17.09](17-microservices/09-async-messaging/) |
| ATAM | SEI's Architecture Tradeoff Analysis Method | [18.01](18-app-architecture/01-quality-attributes/) |
| Atomic commit | A commit containing one logical change | [00.03](00-orientation/03-git-workflow/) |
| Attention | Weighting values by how well queries match keys | [05.07](05-llm-fundamentals/07-attention-from-scratch/) |
| Audit log | Record of who did what and when | [23.10](23-capstone/lessons/10-capstone-agent-tools/) |
| Authentication | Establishing who the caller is | [16.01](16-auth-oauth-jwt/01-authn-vs-authz/) |
| Authorisation matrix | Table of roles, resources and expected access decisions used for tests | [23.14](23-capstone/lessons/14-capstone-security/) |
| Authorization | Deciding what an authenticated caller may do | [16.01](16-auth-oauth-jwt/01-authn-vs-authz/) |
| Authorization server | Issues tokens after authenticating users or clients | [16.06](16-auth-oauth-jwt/06-mini-auth-server/) |
| Autoescaping | Template engine escaping HTML special characters by default | [23.16](23-capstone/lessons/16-capstone-web-ui/) |
| Autograd | Automatic computation of gradients by recording operations | [05.06](05-llm-fundamentals/06-pytorch-essentials/) |
| Back-of-the-envelope estimate | Quick order-of-magnitude calculation | [19.01](19-system-design/01-design-method-estimation/) |
| Background task | Work scheduled to run after the response is sent | [08.07](08-fastapi/07-lifespan-background/) |
| Backpressure | Signalling producers to slow down when consumers are saturated | [19.07](19-system-design/07-queues-workers/) |
| Backpropagation | Computing gradients layer by layer from the output back with the chain rule | [05.04](05-llm-fundamentals/04-neural-net-numpy/) |
| Base model | A model trained only to continue text, before instruction tuning | [05.13](05-llm-fundamentals/13-hf-transformers-intro/) |
| Baseline | Previously accepted results used for comparison | [12.05](12-evaluation-observability/05-eval-ci-gating/) |
| Bearer token | A token whose possession alone grants access | [16.04](16-auth-oauth-jwt/04-oauth2-framework/) |
| Bi-encoder | Embeds query and document separately; fast, indexable | [10.11](10-rag/11-cross-encoder-rerank/) |
| Blameless postmortem | Incident review focused on systems and learning, not blame | [20.05](20-delivery-management/05-delivery-metrics-postmortems/) |
| Blameless retrospective | Review focused on systems and decisions, not individuals | [23.22](23-capstone/lessons/22-capstone-docs-retro/) |
| Block quantisation | Quantising small groups of weights, each with its own scale | [14.06](14-lora-peft/06-quantization-basics/) |
| Blue/green deployment | Switching all traffic between two complete environments | [21.06](21-mlops-llmops/06-deployment-strategies/) |
| BM25 | A lexical ranking function based on term frequency and rarity | [10.08](10-rag/08-bm25-sparse/) |
| Bounded context | Boundary inside which a domain model has one consistent meaning | [17.02](17-microservices/02-bounded-contexts/) |
| BPE | Byte Pair Encoding: building a vocabulary by merging frequent adjacent pairs | [05.02](05-llm-fundamentals/02-tokenization-bpe/) |
| Branch coverage | Measuring which decision outcomes (if/else paths) tests exercised | [03.06](03-code-quality/06-test-design-coverage/) |
| Break-even | The volume at which an up-front cost is repaid by savings | [13.01](13-fine-tuning/01-finetune-or-not/) |
| Broadcasting | NumPy's rule for combining arrays of different shapes | [02.05](02-python-for-ai/05-numpy-vectors/) |
| Budget guard | A check that blocks calls once a spending limit would be exceeded | [07.07](07-llm-apis/07-token-cost-accounting/) |
| Budget ledger | Record of spend per tenant used to enforce limits | [21.09](21-mlops-llmops/09-llm-gateway/) |
| Build context | Files sent to the Docker daemon for a build | [17.16](17-microservices/16-dockerfile-best-practices/) |
| Bulkhead | Isolated resource pool that limits the blast radius of a slow dependency | [19.10](19-system-design/10-reliability-patterns/) |
| Burn rate | Speed at which an SLO error budget is being consumed | [21.10](21-mlops-llmops/10-production-monitoring/) |
| C2PA | Standard for signed content-provenance metadata | [15.09](15-image-generation/09-image-gen-service/) |
| C4 model | Context, Containers, Components, Code: zoom levels for diagrams | [18.02](18-app-architecture/02-documenting-c4-arc42/) |
| Cache-aside | Application loads the cache on a miss and invalidates it on write | [19.04](19-system-design/04-caching-strategies/) |
| Canary release | Gradually shifting a share of traffic to a new version | [21.06](21-mlops-llmops/06-deployment-strategies/) |
| CAP | Consistency vs availability during a network partition | [19.11](19-system-design/11-partitioning-consistency/) |
| Cardinality | Number of distinct label combinations of a metric | [23.12](23-capstone/lessons/12-capstone-observability/) |
| Catastrophic forgetting | Losing earlier abilities after training on a new task | [13.07](13-fine-tuning/07-overfitting-forgetting/) |
| Causal mask | A mask preventing each position from attending to later positions | [05.08](05-llm-fundamentals/08-multihead-masking-positions/) |
| Certificate-bound token | A token usable only with a specific client certificate (RFC 8705) | [16.10](16-auth-oauth-jwt/10-service-auth/) |
| Chain-of-thought | Prompting a model to write intermediate reasoning before its answer | [06.03](06-prompt-engineering/03-reasoning-prompts/) |
| Charter | Short document fixing a project's purpose, scope, metrics and constraints | [23.01](23-capstone/lessons/01-capstone-kickoff/) |
| Chat Completions API | The HTTP API shape of role-tagged messages in, one assistant message out | [07.01](07-llm-apis/01-api-anatomy/) |
| Chat template | The rule for flattening role-tagged messages into one token sequence | [05.15](05-llm-fundamentals/15-base-to-assistant/) |
| Checkpoint | Saved model weights plus the config needed to reload them | [05.10](05-llm-fundamentals/10-tiny-gpt-training/) |
| Chinchilla rule | Compute-optimal training uses about 20 tokens per parameter | [05.14](05-llm-fundamentals/14-scaling-laws-memory/) |
| Choreography | Coordination through events, without a central controller | [17.10](17-microservices/10-data-ownership-sagas/) |
| Chunk | A piece of a document indexed and retrieved as a unit | [10.01](10-rag/01-rag-overview/) |
| Chunk overlap | Text repeated between neighbouring chunks to keep context | [23.06](23-capstone/lessons/06-capstone-ingestion/) |
| Circuit breaker | Component that fails fast after repeated downstream failures | [17.08](17-microservices/08-sync-communication/) |
| Citation validation | Checking that cited source numbers exist in the prompt's sources | [23.09](23-capstone/lessons/09-capstone-qa-api/) |
| Claim | A statement inside a token, such as `sub` or `exp` | [16.03](16-auth-oauth-jwt/03-jwt-anatomy/) |
| Classification head | A small layer on top of an encoder that outputs label scores | [13.05](13-fine-tuning/05-finetune-encoder-classifier/) |
| Classifier-free guidance | Extrapolating from unconditional towards conditional predictions | [15.05](15-image-generation/05-classifier-free-guidance/) |
| Client credentials | OAuth grant where a service authenticates as itself | [16.10](16-auth-oauth-jwt/10-service-auth/) |
| Code challenge | Hash of the verifier sent at the start of the flow | [16.05](16-auth-oauth-jwt/05-auth-code-pkce/) |
| Code verifier | Secret random string kept by the client | [16.05](16-auth-oauth-jwt/05-auth-code-pkce/) |
| CODEOWNERS | GitHub file mapping paths to required reviewers | [20.03](20-delivery-management/03-branching-code-review/) |
| Cohen's kappa | Agreement between raters corrected for chance | [12.04](12-evaluation-observability/04-llm-as-judge/) |
| Collection | A named set of vectors sharing one distance metric | [09.04](09-embeddings-vectordb/04-chroma-basics/) |
| Compensating action | Operation that semantically undoes an earlier step | [17.10](17-microservices/10-data-ownership-sagas/) |
| Component test | Test of one service through its real interface with dependencies faked | [17.13](17-microservices/13-testing-unit-component/) |
| Compose file | YAML description of a multi-container application | [17.17](17-microservices/17-docker-compose-platform/) |
| Composition root | The single place where the object graph is assembled | [04.05](04-architecture-mvc/05-dependency-injection/) |
| Concurrency group | GitHub Actions setting that cancels or queues overlapping runs | [23.18](23-capstone/lessons/18-capstone-cicd/) |
| Consistent hashing | Key-to-node mapping that moves few keys when nodes change | [19.03](19-system-design/03-scalability-load-balancing/) |
| Consumer group | Set of consumers sharing a stream's messages | [17.09](17-microservices/09-async-messaging/) |
| Consumer-driven contract | Expectations written by a consumer and verified by the provider | [17.14](17-microservices/14-testing-contracts/) |
| Contamination | Test data leaking into a model's training data | [12.01](12-evaluation-observability/01-why-eval-hard/) |
| Content hash | Fingerprint of content used to detect changes | [23.06](23-capstone/lessons/06-capstone-ingestion/) |
| Context budget | The tokens available for retrieved text in a prompt | [10.12](10-rag/12-prompt-assembly-citations/) |
| Context manager | An object used with `with` that guarantees setup and cleanup | [02.07](02-python-for-ai/07-errors-context-managers/) |
| Context map | Diagram of bounded contexts and their relationships | [17.02](17-microservices/02-bounded-contexts/) |
| Context window | The maximum number of tokens a model can attend over | [05.12](05-llm-fundamentals/12-kv-cache-context/) |
| Contextual retrieval | Prepending LLM-written document context to chunks before indexing | [10.13](10-rag/13-contextual-retrieval/) |
| Continuous batching | Adding and removing sequences at every decoding step | [19.08](19-system-design/08-batching-inference/) |
| Contract snapshot | A stored copy of the API description compared on every build | [08.11](08-fastapi/11-api-testing/) |
| ControlNet | A trainable conditioning branch attached through zero convolutions | [15.08](15-image-generation/08-adapting-image-models/) |
| Conventional Commits | A message convention: `type(scope): summary` | [00.03](00-orientation/03-git-workflow/) |
| Conversation buffer | Recent turns kept verbatim within a budget | [11.06](11-agents/06-agent-memory/) |
| Coroutine | A function defined with `async def` that can pause at `await` | [02.04](02-python-for-ai/04-asyncio-basics/) |
| Correlation ID | An identifier shared by all log lines of one request | [03.09](03-code-quality/09-structured-logging/) |
| CORS | Cross-Origin Resource Sharing: browser rules for calling another origin | [08.10](08-fastapi/10-errors-middleware/) |
| Cosine similarity | The cosine of the angle between two vectors; 1 means the same direction | [02.05](02-python-for-ai/05-numpy-vectors/) |
| Counter | A monotonically increasing metric | [12.07](12-evaluation-observability/07-metrics-prometheus/) |
| Cross-attention | Attention from image features to text embeddings | [15.06](15-image-generation/06-latent-diffusion-sd/) |
| Cross-encoder | Scores a query-document pair jointly; slower, more accurate | [10.11](10-rag/11-cross-encoder-rerank/) |
| Cross-entropy | The negative log-probability assigned to the correct answer, averaged | [05.05](05-llm-fundamentals/05-softmax-crossentropy/) |
| Cursor pagination | Paging with an opaque pointer to the last seen item instead of an offset | [08.12](08-fastapi/12-api-design-standards/) |
| Cycle time | Time from starting work on an item to finishing it | [20.01](20-delivery-management/01-agile-scrum-kanban/) |
| Data drift | A change in the input distribution over time | [12.08](12-evaluation-observability/08-online-feedback-drift/) |
| Data leakage | Evaluation data appearing in training data | [13.02](13-fine-tuning/02-sft-dataset-design/) |
| Data minimisation | Collecting and processing only the data needed for a purpose | [22.03](22-security-responsible-ai/03-pii-privacy/) |
| Database per service | Each service exclusively owns its data store | [17.06](17-microservices/06-ticket-service/) |
| Dataclass | A class whose boilerplate methods are generated from annotated fields | [02.01](02-python-for-ai/01-modern-python/) |
| Datasheet | Document describing a dataset's origin, composition and intended uses | [22.07](22-security-responsible-ai/07-responsible-ai-docs/) |
| DDIM | Denoising diffusion implicit models: a fast, optionally deterministic sampler | [15.04](15-image-generation/04-ddim-sampling/) |
| Dead-letter queue | Holding area for messages that repeatedly fail | [19.07](19-system-design/07-queues-workers/) |
| Default deny | Refuse unless a rule explicitly allows | [16.09](16-auth-oauth-jwt/09-authorization-models/) |
| Defence in depth | Several independent security layers so one failure is not fatal | [22.02](22-security-responsible-ai/02-injection-defence-in-depth/) |
| Definition of Done | Shared criteria an increment must meet | [20.01](20-delivery-management/01-agile-scrum-kanban/) |
| Demographic parity | Equal positive-decision rates across groups | [22.06](22-security-responsible-ai/06-bias-hallucination/) |
| Denoiser | A network predicting the noise added to an input | [15.03](15-image-generation/03-tiny-ddpm-train/) |
| Deny overrides | An explicit deny wins over any allow | [16.09](16-auth-oauth-jwt/09-authorization-models/) |
| Dependency injection | Giving a class its collaborators instead of letting it create them | [04.05](04-architecture-mvc/05-dependency-injection/) |
| Dependency override | Replacing a dependency in tests through app.dependency_overrides | [08.04](08-fastapi/04-fastapi-dependencies/) |
| Dependency rule | Source-code imports must point only in one direction, toward the core | [04.03](04-architecture-mvc/03-layered-architecture/) |
| Depends | FastAPI's mechanism for injecting per-request dependencies into handlers | [08.04](08-fastapi/04-fastapi-dependencies/) |
| Deployment | Kubernetes object managing replicated pods and rolling updates | [21.07](21-mlops-llmops/07-kubernetes-essentials/) |
| Design document | Written proposal describing requirements, design and trade-offs | [19.12](19-system-design/12-design-enterprise-assistant/) |
| Discovery document | Provider metadata at /.well-known/openid-configuration | [16.07](16-auth-oauth-jwt/07-oidc-id-tokens/) |
| Disparate impact ratio | Lowest group selection rate divided by the highest | [22.06](22-security-responsible-ai/06-bias-hallucination/) |
| Disqualifier | A requirement that rules a style out regardless of score | [18.03](18-app-architecture/03-architecture-styles/) |
| Distillation | Training a smaller model to imitate a larger one | [13.01](13-fine-tuning/01-finetune-or-not/) |
| Distilled model | A model trained to imitate a slower one in fewer steps | [15.07](15-image-generation/07-diffusers-pipelines/) |
| Distributional hypothesis | Words in similar contexts tend to have similar meanings | [05.03](05-llm-fundamentals/03-embeddings-intro/) |
| DoRA | Weight-decomposed LoRA: separate magnitude and direction | [14.08](14-lora-peft/08-other-peft-methods/) |
| DORA metrics | Deployment frequency, lead time, change failure rate, time to restore | [20.05](20-delivery-management/05-delivery-metrics-postmortems/) |
| Double quantisation | Quantising the quantisation scales themselves | [14.07](14-lora-peft/07-qlora/) |
| DPO | Direct Preference Optimization: tuning on preference pairs without RL | [05.15](05-llm-fundamentals/15-base-to-assistant/) |
| Drift | Unintended differences between environments or between code and reality | [21.08](21-mlops-llmops/08-iac-environments/) |
| Driver | A requirement or constraint that shapes an architecture decision | [17.01](17-microservices/01-monolith-vs-microservices/) |
| Dry run | Executing a pipeline end to end at tiny scale to check it works | [23.15](23-capstone/lessons/15-capstone-lora-router/) |
| Dynamic axis | Input dimension allowed to vary, such as batch size | [21.04](21-mlops-llmops/04-onnx-export-serve/) |
| Early stopping | Stopping training when validation loss stops improving | [13.07](13-fine-tuning/07-overfitting-forgetting/) |
| Embedding | A dense vector representing a token, sentence or item so that similar things are close | [05.03](05-llm-fundamentals/03-embeddings-intro/) |
| Encoder | A transformer that maps text to contextual vectors (BERT-style) | [13.05](13-fine-tuning/05-finetune-encoder-classifier/) |
| End-to-end test | Test of a user journey through the deployed system | [17.15](17-microservices/15-testing-integration-e2e/) |
| Energy distance | A distance between two sample sets used to compare distributions | [15.01](15-image-generation/01-generative-models-map/) |
| Entanglement | ML debt where changing one input changes everything | [21.01](21-mlops-llmops/01-mlops-lifecycle/) |
| Entity | A domain object with a persistent identity | [04.07](04-architecture-mvc/07-domain-modeling/) |
| Equal opportunity | Equal true-positive rates across groups | [22.06](22-security-responsible-ai/06-bias-hallucination/) |
| Error budget | The amount of unreliability an SLO allows | [01.03](01-sdlc-planning/03-nfr-slos/) |
| ETag | A version identifier for a response, used for conditional requests | [08.01](08-fastapi/01-rest-http-basics/) |
| EU AI Act | EU regulation on AI systems, in force since 1 August 2024 | [22.07](22-security-responsible-ai/07-responsible-ai-docs/) |
| Eval harness | Code that runs a system over test cases and scores the results | [12.02](12-evaluation-observability/02-golden-datasets-harness/) |
| Evaluation gate | CI step that fails when quality metrics drop below thresholds | [23.11](23-capstone/lessons/11-capstone-evals/) |
| Evaluator-optimiser | A generate-evaluate feedback loop between two calls | [11.08](11-agents/08-workflow-patterns/) |
| Event storming | Workshop technique built around domain events | [17.02](17-microservices/02-bounded-contexts/) |
| Exact k-NN | Finding the k closest vectors by comparing against all of them | [09.02](09-embeddings-vectordb/02-similarity-nearest-neighbors/) |
| Exactly-once processing | Duplicate deliveries have no additional effect | [17.11](17-microservices/11-idempotency-delivery/) |
| Exec form | JSON-array CMD/ENTRYPOINT that runs without a shell | [17.16](17-microservices/16-dockerfile-best-practices/) |
| Exfiltration | Smuggling data out, e.g. through a URL the client fetches | [22.02](22-security-responsible-ai/02-injection-defence-in-depth/) |
| Expand and contract | Changing schemas in backward-compatible steps across releases | [08.09](08-fastapi/09-alembic-migrations/) |
| Experiment | Named group of runs | [21.02](21-mlops-llmops/02-mlflow-tracking/) |
| Exponential backoff | Waiting longer after each failed attempt, e.g. 1 s, 2 s, 4 s | [02.07](02-python-for-ai/07-errors-context-managers/) |
| Extraction | Pulling structured fields out of unstructured text | [06.06](06-prompt-engineering/06-enterprise-task-prompts/) |
| Extractive answer | An answer copied from source text rather than generated freely | [10.17](10-rag/17-policy-qa-service/) |
| Faithfulness | Share of answer claims supported by the retrieved context | [10.15](10-rag/15-rag-eval-generation/) |
| Fallback | Safe default used when the model cannot produce a valid answer | [17.07](17-microservices/07-triage-service/) |
| Fallback chain | Ordered alternatives tried when the primary fails | [19.10](19-system-design/10-reliability-patterns/) |
| Fallback provider | Alternative model used when the primary fails | [23.08](23-capstone/lessons/08-capstone-llm-gateway/) |
| False-positive rate | Share of benign inputs wrongly blocked | [22.02](22-security-responsible-ai/02-injection-defence-in-depth/) |
| FastMCP | The Python MCP SDK's decorator-based server API | [11.10](11-agents/10-mcp-server/) |
| Feature flag | Runtime switch that hides incomplete features | [20.03](20-delivery-management/03-branching-code-review/) |
| Few-shot prompting | Including solved examples in the prompt to show the task | [06.02](06-prompt-engineering/02-few-shot-instructions/) |
| Finding | Documented weakness with severity, reproduction and owner | [22.08](22-security-responsible-ai/08-red-teaming/) |
| Fine-tuning | Further training a pre-trained model on task-specific data | [13.01](13-fine-tuning/01-finetune-or-not/) |
| finish_reason | Why the model stopped: end of answer, length limit, tool call, filter | [07.01](07-llm-apis/01-api-anatomy/) |
| Fitness function | Automated check that an architectural characteristic holds | [18.06](18-app-architecture/06-architecture-evolution/) |
| Fix rate | Share of failing outputs repaired by revision | [11.07](11-agents/07-reflection-guardrails/) |
| Fixture | A function that provides setup (and teardown) to tests by name | [03.05](03-code-quality/05-pytest-fundamentals/) |
| Forward process | The fixed procedure that gradually adds noise to data | [15.02](15-image-generation/02-diffusion-intuition/) |
| Game day | Planned exercise simulating an incident | [23.20](23-capstone/lessons/20-capstone-k8s-runbook/) |
| GAN | Generative adversarial network: generator vs discriminator | [15.01](15-image-generation/01-generative-models-map/) |
| Generator | A function that yields values lazily, one at a time | [02.06](02-python-for-ai/06-data-streaming/) |
| GGUF | llama.cpp's file format for quantised models | [14.06](14-lora-peft/06-quantization-basics/) |
| GitFlow | Branching model with develop, release and hotfix branches | [20.03](20-delivery-management/03-branching-code-review/) |
| Golden set | A curated list of inputs with expected outputs used for evaluation | [06.08](06-prompt-engineering/08-prompt-regression-tests/) |
| Graceful degradation | Disabling non-essential features under stress | [19.10](19-system-design/10-reliability-patterns/) |
| Gradient accumulation | Summing gradients over micro-batches before an optimiser step | [13.04](13-fine-tuning/04-training-loop-mechanics/) |
| Gradient clipping | Limiting the gradient norm to stabilise training | [13.04](13-fine-tuning/04-training-loop-mechanics/) |
| Gradient descent | Updating parameters a small step against the gradient of the loss | [05.04](05-llm-fundamentals/04-neural-net-numpy/) |
| Grant | A method for a client to obtain an access token | [16.04](16-auth-oauth-jwt/04-oauth2-framework/) |
| GraphQL | Query language letting clients select the fields they need | [18.04](18-app-architecture/04-integration-styles/) |
| GraphRAG | RAG over an extracted knowledge graph and community summaries | [10.16](10-rag/16-advanced-rag/) |
| Groundedness | Degree to which claims are supported by provided sources | [22.06](22-security-responsible-ai/06-bias-hallucination/) |
| Grounding | Constraining answers to provided evidence | [10.12](10-rag/12-prompt-assembly-citations/) |
| Grouped split | Splitting by a group key so related examples stay together | [13.02](13-fine-tuning/02-sft-dataset-design/) |
| gRPC | RPC framework using Protocol Buffers over HTTP/2 | [18.04](18-app-architecture/04-integration-styles/) |
| Guardrail | A check that blocks, repairs or escalates unsafe output | [11.07](11-agents/07-reflection-guardrails/) |
| Guardrail check | A deterministic validation applied to model output before use | [06.06](06-prompt-engineering/06-enterprise-task-prompts/) |
| Guidance scale (w) | How strongly sampling is pushed towards the condition | [15.05](15-image-generation/05-classifier-free-guidance/) |
| Half-open | Breaker state that allows a trial request | [17.08](17-microservices/08-sync-communication/) |
| Hallucination | Model output not supported by its inputs or by facts | [10.15](10-rag/15-rag-eval-generation/) |
| Harness | A script that runs checks the same way every time | [00.05](00-orientation/05-verify-harness/) |
| Heading path | The chain of section titles above a chunk | [10.05](10-rag/05-chunking-structure/) |
| HEALTHCHECK | Container instruction telling the runtime how to probe service health | [23.17](23-capstone/lessons/17-capstone-docker/) |
| Histogram | Bucketed observations used to estimate percentiles | [12.07](12-evaluation-observability/07-metrics-prometheus/) |
| Hit rate | Fraction of questions with at least one relevant result in the top k | [10.14](10-rag/14-rag-eval-retrieval/) |
| HNSW | A layered proximity graph used for fast approximate search | [09.03](09-embeddings-vectordb/03-ann-hnsw-faiss/) |
| HPA | HorizontalPodAutoscaler: scales replicas on metrics | [21.07](21-mlops-llmops/07-kubernetes-essentials/) |
| HttpOnly cookie | Cookie that JavaScript cannot read | [23.16](23-capstone/lessons/16-capstone-web-ui/) |
| Hugging Face Hub | A public registry of models, datasets and demos | [05.13](05-llm-fundamentals/13-hf-transformers-intro/) |
| Human in the loop | Requiring a person to approve certain actions | [11.04](11-agents/04-safe-tool-execution/) |
| Hybrid search | Combining lexical and semantic retrieval | [10.09](10-rag/09-hybrid-rrf/) |
| HyDE | Searching with the embedding of a generated hypothetical answer | [10.10](10-rag/10-query-transformation/) |
| ID token | JWT describing the user's authentication, addressed to the client | [16.07](16-auth-oauth-jwt/07-oidc-id-tokens/) |
| Idempotency key | A client-supplied key that makes retried POST requests safe | [08.12](08-fastapi/12-api-design-standards/) |
| Idempotent | Repeating the request has the same effect as sending it once | [08.01](08-fastapi/01-rest-http-basics/) |
| Idempotent operation | Operation that has the same effect whether run once or many times | [23.06](23-capstone/lessons/06-capstone-ingestion/) |
| IDF | Inverse document frequency: rarer terms count more | [10.08](10-rag/08-bm25-sparse/) |
| Idle timeout | Closing a stream when no data arrives for a set time | [19.09](19-system-design/09-streaming-at-scale/) |
| img2img | Generating from a partially noised input image | [15.08](15-image-generation/08-adapting-image-models/) |
| import-linter | Tool that enforces import rules between Python packages | [18.06](18-app-architecture/06-architecture-evolution/) |
| In-context learning | A model performing a task from instructions and examples in its prompt | [06.02](06-prompt-engineering/02-few-shot-instructions/) |
| Indirect prompt injection | Injected instructions arriving in fetched or retrieved content | [06.07](06-prompt-engineering/07-prompt-injection/) |
| Infrastructure as code | Defining infrastructure in versioned, reviewable files | [21.08](21-mlops-llmops/08-iac-environments/) |
| Inpainting | Regenerating a masked region of an image | [15.08](15-image-generation/08-adapting-image-models/) |
| insufficient_scope | RFC 6750 error for a valid token lacking a scope | [16.08](16-auth-oauth-jwt/08-protect-fastapi/) |
| Intent classification | Assigning a message to one of a fixed set of purposes | [23.15](23-capstone/lessons/15-capstone-lora-router/) |
| Interrupt | Pausing a graph run, often for human approval | [11.11](11-agents/11-graph-orchestration/) |
| Inversion | Running a deterministic sampler backwards to find an image's noise | [15.04](15-image-generation/04-ddim-sampling/) |
| Jinja2 | A Python template engine with variables, loops and conditionals | [06.05](06-prompt-engineering/05-prompt-templates/) |
| Jitter | Randomness added to retry delays so clients do not retry in lock-step | [07.06](07-llm-apis/06-retries-timeouts/) |
| Job dependency | `needs:` relation ordering jobs in a workflow | [23.18](23-capstone/lessons/18-capstone-cicd/) |
| JSON Lines | A text format with one JSON value per line | [02.06](02-python-for-ai/06-data-streaming/) |
| JSON Schema | A standard format describing the shape of JSON data | [02.03](02-python-for-ai/03-pydantic-validation/) |
| JSON-RPC 2.0 | A lightweight remote-procedure-call format in JSON | [11.09](11-agents/09-mcp-concepts/) |
| JWKS | JSON Web Key Set: published public keys | [16.06](16-auth-oauth-jwt/06-mini-auth-server/) |
| JWT | JSON Web Token: signed, base64url-encoded claims | [16.03](16-auth-oauth-jwt/03-jwt-anatomy/) |
| Key result | Measurable outcome that shows progress on an objective | [20.02](20-delivery-management/02-roadmaps-okrs/) |
| KV cache | Stored keys and values of past tokens, reused at each generation step | [05.12](05-llm-fundamentals/12-kv-cache-context/) |
| Label cardinality | The number of distinct label values, which drives storage cost | [12.07](12-evaluation-observability/07-metrics-prometheus/) |
| Language model | A model that assigns probabilities to sequences of tokens | [05.01](05-llm-fundamentals/01-language-models-ngram/) |
| Latency budget | Allocation of an end-to-end latency target across components | [19.01](19-system-design/01-design-method-estimation/) |
| Latent diffusion | Running diffusion in a learned compressed space | [15.06](15-image-generation/06-latent-diffusion-sd/) |
| Layered architecture | Organising code in layers that only depend on lower layers | [04.03](04-architecture-mvc/03-layered-architecture/) |
| LayerNorm | Normalising each token's features to zero mean and unit variance, then scaling | [05.09](05-llm-fundamentals/09-transformer-block/) |
| Lead time for changes | Time from commit to running in production | [20.05](20-delivery-management/05-delivery-metrics-postmortems/) |
| Least connections | Routing to the backend with the fewest in-flight requests | [19.03](19-system-design/03-scalability-load-balancing/) |
| Least privilege | Granting only the permissions a task strictly needs | [11.04](11-agents/04-safe-tool-execution/) |
| Lesson | A folder with `README.md`, code and tests that teaches one concept | [00.01](00-orientation/01-course-map/) |
| Lifespan | Startup and shutdown logic wrapped around an application's lifetime | [08.07](08-fastapi/07-lifespan-background/) |
| Linter | A tool that finds likely bugs and style problems without running the code | [03.03](03-code-quality/03-linting-formatting-ruff/) |
| Little's Law | L = λW: items in system equal arrival rate times time in system | [19.02](19-system-design/02-llm-capacity-planning/) |
| Liveness / readiness | Health questions: is it running / can it take traffic | [17.12](17-microservices/12-config-discovery-12factor/) |
| LLM gateway | Shared service routing requests to model providers with policies | [21.09](21-mlops-llmops/09-llm-gateway/) |
| LLM port | Interface the application uses to call any language model provider | [17.07](17-microservices/07-triage-service/) |
| LLM-as-judge | Using a model with a rubric to grade outputs | [10.15](10-rag/15-rag-eval-generation/) |
| LLMOps | MLOps applied to LLM applications: prompts, providers, evaluations | [21.01](21-mlops-llmops/01-mlops-lifecycle/) |
| Load shedding | Rejecting some requests early to protect the rest | [19.10](19-system-design/10-reliability-patterns/) |
| Load test | Measuring behaviour under realistic or peak traffic | [23.19](23-capstone/lessons/19-capstone-load-test/) |
| Loader | Code that turns a file into text plus metadata | [10.02](10-rag/02-document-loading/) |
| Lock file | A fully resolved list of every direct and transitive dependency | [00.02](00-orientation/02-dev-environment/) |
| Logical model name | Application-facing alias mapped to concrete deployments | [21.09](21-mlops-llmops/09-llm-gateway/) |
| Logit | A raw, unnormalised score output by a model before softmax | [05.05](05-llm-fundamentals/05-softmax-crossentropy/) |
| Long-term memory | Facts stored outside the prompt and retrieved when relevant | [11.06](11-agents/06-agent-memory/) |
| LoRA | Low-rank adaptation: learning a weight update as a product of thin matrices | [14.02](14-lora-peft/02-lora-from-scratch/) |
| LoRA adapter | Small trainable low-rank matrices added to a frozen model | [23.15](23-capstone/lessons/15-capstone-lora-router/) |
| Loss masking | Excluding some tokens (labels = -100) from the training loss | [13.03](13-fine-tuning/03-chat-templates-masking/) |
| Lost in the middle | Models' weaker use of information placed mid-context | [10.12](10-rag/12-prompt-assembly-citations/) |
| LRU | Evict the least recently used entry | [19.04](19-system-design/04-caching-strategies/) |
| Luhn check | Checksum used to validate card numbers | [23.14](23-capstone/lessons/14-capstone-security/) |
| Managed fine-tuning | Training a private model variant through a provider's API | [13.10](13-fine-tuning/10-managed-finetuning-formats/) |
| Manifest | A record of what was indexed, with hashes, for incremental updates | [10.06](10-rag/06-ingestion-pipeline/) |
| Matrix | Running a job once per combination of values | [17.18](17-microservices/18-ci-cd-github-actions/) |
| Maturity level | Degree of automation in the ML lifecycle | [21.01](21-mlops-llmops/01-mlops-lifecycle/) |
| MCP | Model Context Protocol: an open standard connecting AI apps to tools and data | [11.09](11-agents/09-mcp-concepts/) |
| MCP host | The application that runs MCP clients and talks to the model | [11.09](11-agents/09-mcp-concepts/) |
| Mean pooling | Averaging token vectors (ignoring padding) into one vector | [09.01](09-embeddings-vectordb/01-sentence-embeddings/) |
| merge_and_unload | PEFT call that folds adapters into base weights | [14.05](14-lora-peft/05-adapter-merge-serve/) |
| Merging | Folding the adapter into the base weights for inference | [14.02](14-lora-peft/02-lora-from-scratch/) |
| Mermaid | Text-based diagram syntax rendered by GitHub | [18.02](18-app-architecture/02-documenting-c4-arc42/) |
| Metadata filter | A structured condition applied alongside vector similarity | [09.04](09-embeddings-vectordb/04-chroma-basics/) |
| Microservice | Independently deployable service owning one business capability and its data | [17.01](17-microservices/01-monolith-vs-microservices/) |
| Middleware | Code that wraps every request and response | [08.10](08-fastapi/10-errors-middleware/) |
| Migration | A versioned script that changes a database schema up or down | [08.09](08-fastapi/09-alembic-migrations/) |
| MITRE ATLAS | Knowledge base of adversary tactics and techniques against AI systems | [22.08](22-security-responsible-ai/08-red-teaming/) |
| MLOps | Practices for reliably building, deploying and operating ML systems | [21.01](21-mlops-llmops/01-mlops-lifecycle/) |
| MMR | Maximal marginal relevance: balances relevance against redundancy | [10.07](10-rag/07-dense-retrieval-mmr/) |
| Mode collapse | A generator producing only a few kinds of output | [15.01](15-image-generation/01-generative-models-map/) |
| Model card | Documentation of a model's purpose, data, evaluation and limits | [14.09](14-lora-peft/09-adapter-eval-deploy/) |
| Model registry | A catalogue of model artefacts with versions and metadata | [14.09](14-lora-peft/09-adapter-eval-deploy/) |
| Moderation | Classification of content into harm categories | [22.05](22-security-responsible-ai/05-output-safety-guardrails/) |
| Modular monolith | Single deployable with enforced internal module boundaries | [17.01](17-microservices/01-monolith-vs-microservices/) |
| Module | A group of lessons that share one pinned `requirements.txt` | [00.01](00-orientation/01-course-map/) |
| Monte Carlo | Estimating outcomes by random sampling many simulated runs | [01.05](01-sdlc-planning/05-estimation/) |
| MoSCoW | Prioritisation into Must, Should, Could and Won't | [01.06](01-sdlc-planning/06-risks-scope-milestones/) |
| MRR | Mean reciprocal rank of the first relevant result | [09.06](09-embeddings-vectordb/06-embedding-model-selection/) |
| MTEB | A public benchmark comparing embedding models across many tasks | [09.06](09-embeddings-vectordb/06-embedding-model-selection/) |
| Multi-adapter serving | Serving many adapters on one shared base model | [14.05](14-lora-peft/05-adapter-merge-serve/) |
| Multi-hop retrieval | Chaining retrievals through an intermediate entity | [10.16](10-rag/16-advanced-rag/) |
| Multi-stage build | Dockerfile with several FROM stages, copying artefacts between them | [17.16](17-microservices/16-dockerfile-best-practices/) |
| MVC | Model-View-Controller: separating data and rules, presentation and input handling | [04.01](04-architecture-mvc/01-mvc-explained/) |
| mypy | A static type checker for Python | [03.04](03-code-quality/04-static-typing-mypy/) |
| Named volume | Docker-managed persistent storage referenced by name | [17.17](17-microservices/17-docker-compose-platform/) |
| nDCG | Normalised discounted cumulative gain, a ranking quality score | [09.06](09-embeddings-vectordb/06-embedding-model-selection/) |
| Near miss | Similar-looking query that needs a different answer | [19.05](19-system-design/05-semantic-cache/) |
| Negative prompt | A condition to steer away from | [15.05](15-image-generation/05-classifier-free-guidance/) |
| NF4 | 4-bit NormalFloat: levels at normal-distribution quantiles | [14.07](14-lora-peft/07-qlora/) |
| NFKC | A Unicode normalisation form that folds compatibility characters | [10.03](10-rag/03-cleaning-metadata/) |
| NIST AI RMF | US framework for managing AI risks: Govern, Map, Measure, Manage | [22.07](22-security-responsible-ai/07-responsible-ai-docs/) |
| Noise schedule | The sequence of noise levels β_t over diffusion steps | [15.02](15-image-generation/02-diffusion-intuition/) |
| Non-goal | Something explicitly out of scope | [23.01](23-capstone/lessons/01-capstone-kickoff/) |
| Nonce | Client-chosen value echoed in the ID token to prevent replay | [16.07](16-auth-oauth-jwt/07-oidc-id-tokens/) |
| Normalisation | Canonicalising text before comparison | [12.03](12-evaluation-observability/03-metrics-scorers/) |
| Notebook | A JSON document of code and markdown cells (`.ipynb`) for interactive work | [00.04](00-orientation/04-notebooks-vs-scripts/) |
| Nucleus (top-p) sampling | Sampling from the smallest set of tokens whose probabilities reach p | [05.11](05-llm-fundamentals/11-sampling-decoding/) |
| OAuth 2.0 | Framework for delegated authorization, RFC 6749 | [16.04](16-auth-oauth-jwt/04-oauth2-framework/) |
| OCR | Optical character recognition, for text inside images | [10.02](10-rag/02-document-loading/) |
| Offline eval | Evaluation on curated data before release | [12.01](12-evaluation-observability/01-why-eval-hard/) |
| OIDC | OpenID Connect: identity layer on top of OAuth 2.0 | [16.07](16-auth-oauth-jwt/07-oidc-id-tokens/) |
| OKR | Objective with measurable key results | [20.02](20-delivery-management/02-roadmaps-okrs/) |
| OLAP | Online analytical processing: large scans and aggregations | [18.05](18-app-architecture/05-data-architecture/) |
| OLTP | Online transaction processing: many small consistent reads and writes | [18.05](18-app-architecture/05-data-architecture/) |
| Onboarding guide | Document taking a new contributor from zero to a first change | [23.22](23-capstone/lessons/22-capstone-docs-retro/) |
| Online eval | Evaluation on live traffic and feedback | [12.01](12-evaluation-observability/01-why-eval-hard/) |
| ONNX | Open format for machine learning model graphs | [21.04](21-mlops-llmops/04-onnx-export-serve/) |
| ONNX Runtime | Inference engine for ONNX models | [21.04](21-mlops-llmops/04-onnx-export-serve/) |
| OpenAI-compatible API | De facto HTTP interface for chat completions used by many servers | [21.05](21-mlops-llmops/05-serving-llms/) |
| OpenAPI | A standard, machine-readable description of an HTTP API | [08.02](08-fastapi/02-fastapi-hello/) |
| operationId | Unique identifier of an API operation in an OpenAPI document | [17.04](17-microservices/04-api-first-openapi/) |
| Optimiser state | Extra per-parameter values an optimiser keeps (Adam keeps two) | [14.01](14-lora-peft/01-why-peft/) |
| Orchestrator-workers | A coordinator delegating dynamically created sub-tasks | [11.08](11-agents/08-workflow-patterns/) |
| ORM | Object-relational mapper: maps classes to database tables | [08.08](08-fastapi/08-sqlalchemy-persistence/) |
| Over-blocking | Refusing acceptable content | [22.05](22-security-responsible-ai/05-output-safety-guardrails/) |
| Over-refusal | Refusing a question the system should have answered | [23.11](23-capstone/lessons/11-capstone-evals/) |
| Overfitting | Fitting training data so closely that performance on new data gets worse | [05.10](05-llm-fundamentals/10-tiny-gpt-training/) |
| Overlap | Text shared between neighbouring chunks | [10.04](10-rag/04-chunking-fixed/) |
| Overlay | Environment-specific changes applied on top of a shared base | [21.08](21-mlops-llmops/08-iac-environments/) |
| OWASP LLM Top 10 | OWASP's list of the main security risks for LLM applications | [22.01](22-security-responsible-ai/01-threat-modeling/) |
| PACELC | CAP plus the latency/consistency trade-off in normal operation | [19.11](19-system-design/11-partitioning-consistency/) |
| PagedAttention | KV cache stored in fixed-size blocks to avoid fragmentation | [19.08](19-system-design/08-batching-inference/) |
| Paired comparison | Comparing two systems case by case on the same inputs | [13.08](13-fine-tuning/08-evaluating-finetuned/) |
| Pairwise comparison | Judging which of two answers is better | [12.04](12-evaluation-observability/04-llm-as-judge/) |
| Parametrize | Running one test function over several sets of inputs | [03.05](03-code-quality/05-pytest-fundamentals/) |
| Path filter | Trigger condition limiting a workflow to changes in certain paths | [17.18](17-microservices/18-ci-cd-github-actions/) |
| Path traversal | Escaping an allowed directory with paths like ../../etc | [11.04](11-agents/04-safe-tool-execution/) |
| Pattern matching | The `match` statement, selecting code by the shape of a value | [02.01](02-python-for-ai/01-modern-python/) |
| Payload | JSON metadata attached to a Qdrant point | [09.05](09-embeddings-vectordb/05-qdrant-pgvector/) |
| PCA | Linear projection onto directions of maximum variance | [09.07](09-embeddings-vectordb/07-embedding-visualization/) |
| Peak factor | Ratio of peak to average traffic | [19.01](19-system-design/01-design-method-estimation/) |
| PEFT | Parameter-efficient fine-tuning: training a small set of parameters | [14.01](14-lora-peft/01-why-peft/) |
| PeftModel | A base model wrapped with parameter-efficient adapters | [14.03](14-lora-peft/03-lora-with-peft/) |
| Pending entry | A delivered message not yet acknowledged | [17.09](17-microservices/09-async-messaging/) |
| Permission-aware retrieval | Retrieval that only returns documents the user may read | [19.12](19-system-design/12-design-enterprise-assistant/) |
| Perplexity | exp(average negative log-likelihood per token); lower is better | [05.01](05-llm-fundamentals/01-language-models-ngram/) |
| pgvector | A PostgreSQL extension that adds vector columns and indexes | [09.05](09-embeddings-vectordb/05-qdrant-pgvector/) |
| PII | Personally identifiable information | [22.03](22-security-responsible-ai/03-pii-privacy/) |
| Pin | An exact dependency version (`name==1.2.3`) so results are reproducible | [00.02](00-orientation/02-dev-environment/) |
| Pinned case | A must-pass test case, often a former production bug | [12.05](12-evaluation-observability/05-eval-ci-gating/) |
| pip-audit | Tool checking Python dependencies for known vulnerabilities | [22.04](22-security-responsible-ai/04-secrets-supply-chain/) |
| Pipeline | A diffusers object bundling all components for generation | [15.07](15-image-generation/07-diffusers-pipelines/) |
| PKCE | Proof Key for Code Exchange, RFC 7636 | [16.05](16-auth-oauth-jwt/05-auth-code-pkce/) |
| Placeholder redaction | Replacing sensitive values with typed tokens such as `<EMAIL>` | [23.14](23-capstone/lessons/14-capstone-security/) |
| Plan-and-execute | Generating a full plan first, then executing it step by step | [11.05](11-agents/05-planning-decomposition/) |
| Planner | Component choosing the agent's next step | [23.10](23-capstone/lessons/10-capstone-agent-tools/) |
| Policy test set | Labelled outputs used to test guardrails | [22.05](22-security-responsible-ai/05-output-safety-guardrails/) |
| Polyglot persistence | Using different data stores for different needs | [18.05](18-app-architecture/05-data-architecture/) |
| Port | An interface the application core defines for something it needs | [04.06](04-architecture-mvc/06-ports-adapters-clean/) |
| Port and adapter | Interface owned by the application, implemented by technology-specific adapters | [23.08](23-capstone/lessons/08-capstone-llm-gateway/) |
| Position bias | A judge favouring an answer because of its order | [12.04](12-evaluation-observability/04-llm-as-judge/) |
| pre-commit | A framework that runs checks on staged files before each Git commit | [03.10](03-code-quality/10-quality-gate-precommit/) |
| Pre-release | Version with a hyphen suffix that sorts before the release | [20.04](20-delivery-management/04-release-management/) |
| Precision@k | Fraction of the top k results that are relevant | [10.14](10-rag/14-rag-eval-retrieval/) |
| Preference data | Prompts with a chosen and a rejected response | [13.09](13-fine-tuning/09-preference-dpo/) |
| Prefix tuning | Learning per-layer key/value prefixes | [14.08](14-lora-peft/08-other-peft-methods/) |
| Principal | The authenticated identity and its permissions for a request | [23.05](23-capstone/lessons/05-capstone-auth/) |
| Probe set | A fixed evaluation set for capabilities you want to keep | [13.07](13-fine-tuning/07-overfitting-forgetting/) |
| Problem Details | RFC 9457's standard JSON format for HTTP API errors | [08.10](08-fastapi/10-errors-middleware/) |
| Product quantisation | Compressing vectors into short codes of sub-vector centroids | [09.03](09-embeddings-vectordb/03-ann-hnsw-faiss/) |
| Promotion | Moving an artefact to a higher deployment stage | [14.09](14-lora-peft/09-adapter-eval-deploy/) |
| Prompt caching | Provider-side reuse of computation for a repeated prompt prefix | [07.09](07-llm-apis/09-llm-caching/) |
| Prompt chaining | Feeding one LLM call's output into the next | [11.08](11-agents/08-workflow-patterns/) |
| Prompt injection | Input text that tries to override a model's instructions | [06.07](06-prompt-engineering/07-prompt-injection/) |
| Prompt registry | A store that loads prompts by name and version | [06.05](06-prompt-engineering/05-prompt-templates/) |
| Prompt tuning | Learning soft prompt embeddings prepended to the input | [14.08](14-lora-peft/08-other-peft-methods/) |
| Prompt-completion format | Training rows split into an input prompt and a target completion | [13.06](13-fine-tuning/06-sft-small-llm/) |
| PromQL | Prometheus query language | [21.10](21-mlops-llmops/10-production-monitoring/) |
| Property-based test | A test asserting a rule over many generated inputs | [03.07](03-code-quality/07-property-based-testing/) |
| Property-based testing | Generating many inputs from a specification to test properties | [17.14](17-microservices/14-testing-contracts/) |
| Protocol | A structural interface: any class with matching methods satisfies it | [02.02](02-python-for-ai/02-typing-protocols/) |
| Provider abstraction | One internal interface hiding differences between model vendors | [07.08](07-llm-apis/08-provider-abstraction/) |
| Provider state | Setup that puts the provider in the state an interaction needs | [17.14](17-microservices/14-testing-contracts/) |
| Pseudonymisation | Replacing identifiers with placeholders that can be reversed with a separate key | [22.03](22-security-responsible-ai/03-pii-privacy/) |
| PSI | Population stability index, a drift measure over categories | [12.08](12-evaluation-observability/08-online-feedback-drift/) |
| Public client | A client that cannot keep a secret | [16.04](16-auth-oauth-jwt/04-oauth2-framework/) |
| Pydantic | A library that validates data using Python type hints | [02.03](02-python-for-ai/03-pydantic-validation/) |
| pydantic-settings | Library loading typed settings from environment variables and files | [23.03](23-capstone/lessons/03-capstone-scaffold/) |
| pyproject.toml | The standard file for project metadata and tool configuration | [03.01](03-code-quality/01-src-layout-packaging/) |
| QA scenario | Six-part, measurable statement of a quality requirement | [18.01](18-app-architecture/01-quality-attributes/) |
| QLoRA | LoRA training on a 4-bit quantised, frozen base model | [14.07](14-lora-peft/07-qlora/) |
| Quality attribute | Non-functional property such as availability or latency | [18.01](18-app-architecture/01-quality-attributes/) |
| Quality gate | One command that runs all checks and must pass before merging | [03.10](03-code-quality/10-quality-gate-precommit/) |
| Quantisation | Representing values with fewer bits | [14.06](14-lora-peft/06-quantization-basics/) |
| Query expansion | Generating alternative phrasings to widen retrieval | [10.10](10-rag/10-query-transformation/) |
| Query, key, value | The three projections each token makes for attention | [05.07](05-llm-fundamentals/07-attention-from-scratch/) |
| Quorum | Read/write sets sized so that W + R > N | [19.11](19-system-design/11-partitioning-consistency/) |
| RAG | Retrieval-augmented generation: answering from retrieved documents | [10.01](10-rag/01-rag-overview/) |
| Rank (r) | The inner dimension of the LoRA matrices | [14.02](14-lora-peft/02-lora-from-scratch/) |
| RBAC | Role-based access control: permissions granted through roles | [16.01](16-auth-oauth-jwt/01-authn-vs-authz/) |
| ReAct | Prompting pattern interleaving reasoning, actions and observations | [11.01](11-agents/01-what-is-an-agent/) |
| Readiness probe | Check deciding whether a pod receives traffic | [21.07](21-mlops-llmops/07-kubernetes-essentials/) |
| ReBAC | Relationship-based access control | [16.09](16-auth-oauth-jwt/09-authorization-models/) |
| Recall@k | Fraction of the true top-k neighbours an approximate search returns | [09.02](09-embeddings-vectordb/02-similarity-nearest-neighbors/) |
| Recency decay | Down-weighting older memories over time | [11.06](11-agents/06-agent-memory/) |
| Reciprocal rank fusion | Combining rankings by summing 1 / (k + rank) across methods | [23.07](23-capstone/lessons/07-capstone-retrieval/) |
| Recursive splitter | Splits with progressively finer separators until pieces fit | [10.05](10-rag/05-chunking-structure/) |
| Red teaming | Adversarial testing that simulates real attackers | [22.08](22-security-responsible-ai/08-red-teaming/) |
| Reference model | A frozen copy the policy is regularised against | [13.09](13-fine-tuning/09-preference-dpo/) |
| Reflection | A critique-and-revise step on the model's own output | [11.07](11-agents/07-reflection-guardrails/) |
| Refresh token rotation | Issuing a new refresh token on each use and invalidating the old one | [16.06](16-auth-oauth-jwt/06-mini-auth-server/) |
| Refusal | A model declining to answer, reported separately from content | [07.05](07-llm-apis/05-structured-outputs-api/) |
| Refusal threshold | Minimum relevance required before answering | [23.07](23-capstone/lessons/07-capstone-retrieval/) |
| Regression gate | A check that blocks a change if quality gets worse | [06.08](06-prompt-engineering/08-prompt-regression-tests/) |
| Regression test | Test that keeps a fixed problem from returning | [22.08](22-security-responsible-ai/08-red-teaming/) |
| Rehash on login | Upgrading a stored hash after a successful verification | [16.02](16-auth-oauth-jwt/02-password-hashing/) |
| Release notes | Human-readable summary of what changed in a version | [23.21](23-capstone/lessons/21-capstone-release/) |
| Repair loop | Sending validation errors back to the model to fix its output | [06.04](06-prompt-engineering/04-structured-prompting/) |
| Repair retry | Re-asking the model after an invalid structured response | [17.07](17-microservices/07-triage-service/) |
| Replanning | Revising the remaining plan after a failure or surprise | [11.05](11-agents/05-planning-decomposition/) |
| Repository | An interface that makes persistence look like a collection of domain objects | [04.04](04-architecture-mvc/04-repository-unit-of-work/) |
| Request id | Identifier propagated across services to correlate logs and traces | [17.05](17-microservices/05-gateway-service/) |
| Reranking | Reordering first-stage candidates with a stronger model | [10.11](10-rag/11-cross-encoder-rerank/) |
| Residual connection | Adding a layer's input to its output so the layer learns a correction | [05.09](05-llm-fundamentals/09-transformer-block/) |
| Resource server | The API that accepts and verifies access tokens | [16.08](16-auth-oauth-jwt/08-protect-fastapi/) |
| Response cache | Stored model answers reused for identical requests | [07.09](07-llm-apis/09-llm-caching/) |
| response_model | The schema FastAPI uses to validate and filter what an endpoint returns | [08.03](08-fastapi/03-request-response-models/) |
| Retention policy | Rule for how long each class of data is kept | [22.03](22-security-responsible-ai/03-pii-privacy/) |
| Retry-After | An HTTP header telling clients how long to wait before retrying | [07.06](07-llm-apis/06-retries-timeouts/) |
| RICE | Reach × Impact × Confidence / Effort prioritisation score | [20.02](20-delivery-management/02-roadmaps-okrs/) |
| Risk register | A scored list of what might go wrong with owners and mitigations | [01.06](01-sdlc-planning/06-risks-scope-milestones/) |
| RLHF | Reinforcement learning from human feedback | [05.15](05-llm-fundamentals/15-base-to-assistant/) |
| Roadmap | Ordered plan of future work with rationale | [23.22](23-capstone/lessons/22-capstone-docs-retro/) |
| Rollback | Returning to the previous known-good version | [21.03](21-mlops-llmops/03-model-prompt-registry/) |
| RoPE | Rotary Position Embedding: encoding position by rotating query and key vectors | [05.08](05-llm-fundamentals/08-multihead-masking-positions/) |
| Router | A component that sends a question to the right source or tool | [10.16](10-rag/16-advanced-rag/) |
| Routing | Choosing which handler serves a given method and path | [04.02](04-architecture-mvc/02-mvc-web-frameworks/) |
| RRF | Reciprocal Rank Fusion: merging rankings by summing 1/(k + rank) | [10.09](10-rag/09-hybrid-rrf/) |
| Rubric | Explicit weighted criteria for grading an answer | [12.03](12-evaluation-observability/03-metrics-scorers/) |
| Run | One execution recorded with params, metrics and artifacts | [21.02](21-mlops-llmops/02-mlflow-tracking/) |
| Runbook | Step-by-step operational instructions for a known situation | [20.05](20-delivery-management/05-delivery-metrics-postmortems/) |
| Runbook link | URL in an alert pointing to response steps | [21.10](21-mlops-llmops/10-production-monitoring/) |
| safetensors | A safe, fast file format for tensors | [14.05](14-lora-peft/05-adapter-merge-serve/) |
| Safety filter | A check that rejects disallowed prompts or outputs | [15.09](15-image-generation/09-image-gen-service/) |
| Saga | Sequence of local transactions with compensating actions | [17.10](17-microservices/10-data-ownership-sagas/) |
| Salt | Random per-password value mixed into the hash | [16.02](16-auth-oauth-jwt/02-password-hashing/) |
| SameSite | Cookie attribute limiting when browsers send it on cross-site requests | [23.16](23-capstone/lessons/16-capstone-web-ui/) |
| Saturation point | Load at which latency or errors start rising sharply | [23.19](23-capstone/lessons/19-capstone-load-test/) |
| SBOM | Software bill of materials listing an artifact's components | [22.04](22-security-responsible-ai/04-secrets-supply-chain/) |
| Scaling law | An empirical power-law relation between model size, data, compute and loss | [05.14](05-llm-fundamentals/14-scaling-laws-memory/) |
| Scenario test | A scripted end-to-end task with expected outcome for an agent | [11.12](11-agents/12-helpdesk-agent/) |
| Scheduler | The component implementing the sampling algorithm | [15.06](15-image-generation/06-latent-diffusion-sd/) |
| Scope | A named permission requested by a client | [16.04](16-auth-oauth-jwt/04-oauth2-framework/) |
| Scope key | Attributes that must match exactly before similarity is considered | [19.05](19-system-design/05-semantic-cache/) |
| Scratchpad | The running record of steps the agent reasons over | [11.03](11-agents/03-agent-loop/) |
| Scripted fake | Deterministic stand-in for an external dependency | [17.15](17-microservices/15-testing-integration-e2e/) |
| SDK | Software development kit: a library wrapping an API with typed helpers | [07.02](07-llm-apis/02-openai-sdk/) |
| SDLC | The stages software passes through from idea to retirement | [01.01](01-sdlc-planning/01-what-is-sdlc/) |
| Secret scanning | Detecting credentials in code, config or history | [22.04](22-security-responsible-ai/04-secrets-supply-chain/) |
| SecretStr | A Pydantic type that hides its value in repr and logs | [03.08](03-code-quality/08-configuration-management/) |
| Self-consistency | Sampling several answers and taking a majority vote | [06.03](06-prompt-engineering/03-reasoning-prompts/) |
| Semantic cache | Cache keyed by meaning (embedding similarity) instead of exact text | [19.05](19-system-design/05-semantic-cache/) |
| Semantic conventions | Standard attribute names for telemetry | [12.06](12-evaluation-observability/06-tracing-otel/) |
| Semantic Versioning | MAJOR.MINOR.PATCH scheme signalling compatibility | [20.04](20-delivery-management/04-release-management/) |
| Sentence embedding | A fixed-size vector representing the meaning of a whole text | [09.01](09-embeddings-vectordb/01-sentence-embeddings/) |
| Server-Sent Events | One-way HTTP streaming of text events from server to client | [23.09](23-capstone/lessons/09-capstone-qa-api/) |
| Server-side rendering | Producing HTML on the server for each request | [23.16](23-capstone/lessons/16-capstone-web-ui/) |
| Service | Stable network endpoint selecting pods by label | [21.07](21-mlops-llmops/07-kubernetes-essentials/) |
| Service catalog | Inventory of services with owners, dependencies and objectives | [17.03](17-microservices/03-platform-planning/) |
| Service discovery | Mechanism for locating service instances | [17.12](17-microservices/12-config-discovery-12factor/) |
| service_healthy | depends_on condition that waits for a dependency's health check | [17.17](17-microservices/17-docker-compose-platform/) |
| Session | SQLAlchemy's unit of work and transaction scope | [08.08](08-fastapi/08-sqlalchemy-persistence/) |
| SFT | Supervised fine-tuning on example input/output pairs | [05.15](05-llm-fundamentals/15-base-to-assistant/) |
| SFTTrainer | TRL's trainer for supervised fine-tuning of language models | [13.06](13-fine-tuning/06-sft-small-llm/) |
| Shadow traffic | Copying requests to a new version without using its responses | [21.06](21-mlops-llmops/06-deployment-strategies/) |
| Sharding | Splitting data across nodes by key | [19.11](19-system-design/11-partitioning-consistency/) |
| Ship rule | A pre-agreed criterion for releasing a model | [13.08](13-fine-tuning/08-evaluating-finetuned/) |
| Shrinking | Reducing a failing generated input to the smallest example | [03.07](03-code-quality/07-property-based-testing/) |
| Sign test | A non-parametric test on the counts of wins and losses | [13.08](13-fine-tuning/08-evaluating-finetuned/) |
| Silhouette score | A cluster quality measure from −1 to 1 | [09.07](09-embeddings-vectordb/07-embedding-visualization/) |
| Similarity threshold | A minimum score below which results are dropped | [10.07](10-rag/07-dense-retrieval-mmr/) |
| Slice | A subset of results grouped by a tag or attribute | [12.02](12-evaluation-observability/02-golden-datasets-harness/) |
| Sliding window | Limiter counting events in the trailing time window | [19.06](19-system-design/06-rate-limiting/) |
| SLO | A target for a service level indicator over a time window | [01.03](01-sdlc-planning/03-nfr-slos/) |
| SNR | Signal-to-noise ratio | [15.02](15-image-generation/02-diffusion-intuition/) |
| Span | A timed record of one operation within a trace | [12.06](12-evaluation-observability/06-tracing-otel/) |
| Sprint | Fixed time-box in which a usable increment is produced | [20.01](20-delivery-management/01-agile-scrum-kanban/) |
| src layout | Keeping the package under `src/` so tests must import the installed copy | [03.01](03-code-quality/01-src-layout-packaging/) |
| SSE | Server-Sent Events: a one-way stream of text events over HTTP | [07.03](07-llm-apis/03-streaming-sse/) |
| Startup probe | Probe that delays liveness checks until a slow-starting app is up | [23.20](23-capstone/lessons/20-capstone-k8s-runbook/) |
| State | Random value that ties the redirect to the request (CSRF defence) | [16.05](16-auth-oauth-jwt/05-auth-code-pkce/) |
| State graph | A workflow of nodes and edges operating on shared state | [11.11](11-agents/11-graph-orchestration/) |
| Static batching | Running a fixed batch until all its sequences finish | [19.08](19-system-design/08-batching-inference/) |
| stdio transport | Talking to a local server over its standard input and output | [11.10](11-agents/10-mcp-server/) |
| Sticky routing | Keeping each user on the same version | [21.06](21-mlops-llmops/06-deployment-strategies/) |
| Stop condition | A rule that ends the agent loop | [11.03](11-agents/03-agent-loop/) |
| Story point | A relative unit of size for a story, not an hour count | [01.05](01-sdlc-planning/05-estimation/) |
| StreamingResponse | A response whose body is produced incrementally by a generator | [08.06](08-fastapi/06-streaming-endpoints/) |
| Strict schema | A JSON Schema the provider enforces during decoding | [07.05](07-llm-apis/05-structured-outputs-api/) |
| Stride | The step between window starts: size minus overlap | [10.04](10-rag/04-chunking-fixed/) |
| structlog | Python library for structured (key-value, JSON) logging | [23.12](23-capstone/lessons/12-capstone-observability/) |
| Structured log | A log event recorded as key/value data, usually JSON | [03.09](03-code-quality/09-structured-logging/) |
| Structured output | Model output constrained or validated against a schema | [06.04](06-prompt-engineering/04-structured-prompting/) |
| System prompt | Instructions that frame a whole conversation with a chat model | [06.01](06-prompt-engineering/01-prompt-anatomy/) |
| t-SNE | Non-linear projection that preserves local neighbourhoods | [09.07](09-embeddings-vectordb/07-embedding-visualization/) |
| Target modules | The layers that receive LoRA adapters | [14.03](14-lora-peft/03-lora-with-peft/) |
| Task success rate | Share of scenarios an agent completes correctly | [11.12](11-agents/12-helpdesk-agent/) |
| Technical debt | Future cost created by expedient design or code choices | [18.06](18-app-architecture/06-architecture-evolution/) |
| Temperature | A divisor applied to logits that controls randomness when sampling | [05.11](05-llm-fundamentals/11-sampling-decoding/) |
| Tenant isolation | Guarantee that one customer organisation never sees another's data | [23.04](23-capstone/lessons/04-capstone-domain-persistence/) |
| Tensor | An n-dimensional array, the core data type of PyTorch | [05.06](05-llm-fundamentals/06-pytorch-essentials/) |
| Term saturation | Diminishing returns from repeated occurrences of a term | [10.08](10-rag/08-bm25-sparse/) |
| Test double | A stand-in for a real dependency in a test (stub, spy, mock, fake) | [03.06](03-code-quality/06-test-design-coverage/) |
| Test pyramid | Guideline to have many unit tests and few end-to-end tests | [17.13](17-microservices/13-testing-unit-component/) |
| Think time | Pause between simulated user actions | [23.19](23-capstone/lessons/19-capstone-load-test/) |
| Threat model | Structured analysis of what can go wrong in a system and the responses | [22.01](22-security-responsible-ai/01-threat-modeling/) |
| Time embedding | A vector encoding the diffusion step for the network | [15.03](15-image-generation/03-tiny-ddpm-train/) |
| Token | The unit a model reads: usually a word piece, mapped to an integer | [05.02](05-llm-fundamentals/02-tokenization-bpe/) |
| Token bucket | Limiter allowing bursts up to a capacity with a steady refill rate | [19.06](19-system-design/06-rate-limiting/) |
| Token exchange | RFC 8693: trading one token for another with different audience or scopes | [16.10](16-auth-oauth-jwt/10-service-auth/) |
| Token F1 | Harmonic mean of token precision and recall against a reference | [12.03](12-evaluation-observability/03-metrics-scorers/) |
| Token usage | Counts of input and output tokens reported for a model call | [07.07](07-llm-apis/07-token-cost-accounting/) |
| Tool | Function the agent may call, with a schema and permissions | [23.10](23-capstone/lessons/10-capstone-agent-tools/) |
| Tool calling | A model requesting that application code run a described function | [07.04](07-llm-apis/04-tool-calling-api/) |
| Tool registry | The lookup and execution layer for tools | [11.02](11-agents/02-tool-schemas-registry/) |
| Tool spec | Name, description and argument schema shown to the model | [11.02](11-agents/02-tool-schemas-registry/) |
| Trace | A structured log of every step for debugging and evaluation | [11.03](11-agents/03-agent-loop/) |
| Traceability | Ability to follow a requirement to the code and tests that satisfy it | [23.01](23-capstone/lessons/01-capstone-kickoff/) |
| Trainer | Hugging Face's high-level training loop | [13.05](13-fine-tuning/05-finetune-encoder-classifier/) |
| Training tokens | Tokens processed per epoch; the unit of fine-tuning cost | [13.10](13-fine-tuning/10-managed-finetuning-formats/) |
| Transactional outbox | Writing events in the same transaction as the data change | [17.10](17-microservices/10-data-ownership-sagas/) |
| Trunk-based development | Integrating small changes into main continuously | [20.03](20-delivery-management/03-branching-code-review/) |
| Trust boundary | Point where data moves between components with different trust levels | [22.01](22-security-responsible-ai/01-threat-modeling/) |
| TTFT | Time to first token: delay before the first piece of a streamed answer | [07.03](07-llm-apis/03-streaming-sse/) |
| Twelve-Factor App | A 2011 methodology for building portable, deployable services | [03.02](03-code-quality/02-enterprise-folder-structure/) |
| Twelve-Factor config | Keeping per-deployment settings in environment variables | [03.08](03-code-quality/08-configuration-management/) |
| Type hint | An annotation describing the expected type of a value | [03.04](03-code-quality/04-static-typing-mypy/) |
| U-Net | A convolutional encoder-decoder with skip connections | [15.03](15-image-generation/03-tiny-ddpm-train/) |
| Unit of Work | A pattern that groups changes into one all-or-nothing transaction | [04.04](04-architecture-mvc/04-repository-unit-of-work/) |
| User story | A one-sentence statement of who wants what and why | [01.02](01-sdlc-planning/02-requirements-user-stories/) |
| Utilisation | Share of capacity actually used | [19.02](19-system-design/02-llm-capacity-planning/) |
| Utility tree | Hierarchy of quality attributes and ranked scenarios | [18.01](18-app-architecture/01-quality-attributes/) |
| VAE | Variational autoencoder: latent-variable model trained on a likelihood bound | [15.01](15-image-generation/01-generative-models-map/) |
| Value object | An immutable domain object defined by its values | [04.07](04-architecture-mvc/07-domain-modeling/) |
| Velocity | Story points a team completes per sprint, used for planning | [20.01](20-delivery-management/01-agile-scrum-kanban/) |
| Virtual nodes | Multiple ring positions per node to balance load | [19.03](19-system-design/03-scalability-load-balancing/) |
| Visibility timeout | Period a taken job is hidden before it becomes available again | [19.07](19-system-design/07-queues-workers/) |
| Warmup | Gradually increasing the learning rate at the start of training | [13.04](13-fine-tuning/04-training-loop-mechanics/) |
| Webhook | HTTP callback a provider sends to a consumer when an event happens | [18.04](18-app-architecture/04-integration-styles/) |
| WebSocket | Full-duplex protocol over an upgraded HTTP connection | [19.09](19-system-design/09-streaming-at-scale/) |
| WIP limit | Maximum number of items allowed in a workflow stage | [20.01](20-delivery-management/01-agile-scrum-kanban/) |
| Workflow | LLM calls and tools composed along predefined code paths | [11.01](11-agents/01-what-is-an-agent/) |
| Write-through | Writes go to cache and store together | [19.04](19-system-design/04-caching-strategies/) |
| WWW-Authenticate | Header telling the client how to authenticate | [16.08](16-auth-oauth-jwt/08-protect-fastapi/) |
| Zero convolution | A convolution initialised to zero so it starts as a no-op | [15.08](15-image-generation/08-adapting-image-models/) |
| Zipf distribution | Skewed popularity where few items get most requests | [19.04](19-system-design/04-caching-strategies/) |
| η (eta) | DDIM parameter controlling how much fresh noise is added | [15.04](15-image-generation/04-ddim-sampling/) |
| ᾱ_t (alpha-bar) | The cumulative product of 1 − β, i.e. remaining signal | [15.02](15-image-generation/02-diffusion-intuition/) |
