# 21 · Deployment, MLOps & LLMOps

Packaging, serving, releasing and monitoring models and prompts.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-09-17T22:30:41Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/21-mlops-llmops
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [The ML and LLM lifecycle](01-mlops-lifecycle/) | Hidden Technical Debt in ML Systems (Dec 2015) |
| 02 | [Experiment tracking with MLflow](02-mlflow-tracking/) | MLflow (Jun 2018) |
| 03 | [Model and prompt registry](03-model-prompt-registry/) | MLflow Model Registry (2019) |
| 04 | [Export and serve with ONNX](04-onnx-export-serve/) | ONNX (Sep 2017) |
| 05 | [Serving LLMs](05-serving-llms/) | llama.cpp (Mar 2023), vLLM (2023), Ollama (2023) |
| 06 | [Deployment strategies](06-deployment-strategies/) | Continuous Delivery (2010) |
| 07 | [Kubernetes essentials](07-kubernetes-essentials/) | Kubernetes (Jun 2014) |
| 08 | [Environments, IaC and secrets](08-iac-environments/) | Terraform (2014), Kustomize (2018) |
| 09 | [Build an LLM gateway](09-llm-gateway/) | LiteLLM (2023) |
| 10 | [Production monitoring and alerts](10-production-monitoring/) | Prometheus alerting (2015) |
