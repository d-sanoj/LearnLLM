# Fine-tune, prompt or RAG?

Module 13 · Fine-Tuning · lesson 1 of 10

**Goal.** Decision framework and cost model for choosing between prompting, RAG and tuning.

## Most problems do not need fine-tuning

Three levers change model behaviour, in increasing cost and commitment:

| Lever | Changes | Good for | Poor for |
|---|---|---|---|
| **Prompting** (incl. few-shot) | Instructions and examples at inference | Format, tone, task framing; fast iteration | Very long instructions on every call; knowledge |
| **RAG** | Knowledge in the context | Fresh, private, attributable facts | Changing style or skills |
| **Fine-tuning** | The weights | Consistent format/style, narrow skills, shorter prompts, smaller/cheaper models matching larger ones | Injecting fast-changing facts; tasks without good data |

A practical order: prompt → add examples → add retrieval → *then* fine-tune, ideally to make a **smaller model** match a larger model's quality on a narrow task (distillation), cutting latency and cost. Fine-tuning needs a few hundred to thousands of high-quality examples, an evaluation set, and a plan for retraining when the base model or the task changes.

Fine-tuning pre-trained transformers became mainstream with BERT (October 2018); for LLMs, instruction tuning and chat fine-tuning followed.

## Code

`decision.py` encodes the decision as a function of task traits (needs fresh knowledge, needs citations, style consistency, examples available, latency budget) and includes a break-even cost model: how many requests until a fine-tuned small model's training cost is repaid by cheaper inference and shorter prompts. Tests check the recommendations and the break-even maths.

## Exercises

1. Plug in current prices for two models you could use and recompute the break-even point.
2. Add "data privacy: cannot send data to an API" as a trait and update the decision.

## Run it

```bash
cd course/13-fine-tuning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-finetune-or-not
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- ULMFiT (Jan 2018), BERT (Oct 2018)
