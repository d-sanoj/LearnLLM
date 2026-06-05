# Fine-tune a text classifier

Module 13 · Fine-Tuning · lesson 5 of 10

**Goal.** Fine-tune a small encoder on tiny sentiment data with Trainer; accuracy before and after.

## Fine-tuning an encoder for classification

Before generative LLMs, the standard recipe was: take a pre-trained **encoder** (BERT and its smaller distilled cousins such as DistilBERT, October 2019, and MiniLM), add a small classification head on the pooled output, and fine-tune everything on labelled examples. It remains the cheapest, fastest and often most accurate option for classification, routing, moderation and intent detection: a 22M-parameter encoder runs in milliseconds on a CPU.

Hugging Face's **`Trainer`** wraps the loop from lesson 4: `TrainingArguments` (learning rate, epochs, batch size, evaluation strategy) plus a model, datasets and a metrics function.

Steps:

1. Tokenise texts (`padding`, `truncation`), keep labels as integers.
2. `AutoModelForSequenceClassification.from_pretrained(base, num_labels=2)`: the head is newly initialised (expect a warning).
3. Train for a few epochs; evaluate accuracy on held-out data.

API note: argument names in `TrainingArguments` have changed across `transformers` major versions (for example `evaluation_strategy` became `eval_strategy`, and v5 removed several deprecated arguments). The lock file pins the version this lesson was written against.

## Code

`classifier.py` fine-tunes `sentence-transformers/all-MiniLM-L6-v2` (a MiniLM encoder; we use its encoder weights, not its sentence-embedding head) on 32 tiny support-ticket examples labelled *billing* vs *technical*, and reports held-out accuracy before and after. The test runs the whole thing on CPU in well under a minute when the model is in your Hugging Face cache, and is skipped otherwise.

## Exercises

1. Add a third label and a confusion matrix with scikit-learn.
2. Compare with logistic regression on frozen sentence embeddings (module 09). Which wins with 32 examples?

## Run it

```bash
cd course/13-fine-tuning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-finetune-encoder-classifier
python classifier.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- DistilBERT (Oct 2019)
- Care: Trainer APIs shift between transformers 4.x and 5.x.
