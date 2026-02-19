# Train a tiny GPT on CPU

Module 05 · LLM Fundamentals · lesson 10 of 15

**Goal.** Character-level GPT trained in about a minute; loss must fall; checkpoint saved.

## Train a language model on your laptop

Everything from this module comes together: a tokenizer, a GPT, cross-entropy loss and a training loop. The model is tiny and character-level, so it trains on a CPU in about a minute, but every step is the same as for a large model:

1. **Tokenise** the text (here: one token per character).
2. Sample random **windows** of `context` tokens; the target is the same window shifted by one. Each window gives `context` training examples at once, thanks to causal masking.
3. Forward pass → logits → **cross-entropy** against targets.
4. Backward pass, **AdamW** step (Loshchilov and Hutter, 2017), repeat.
5. Track **training and validation loss**; validation loss rising while training loss falls means overfitting.
6. Save a **checkpoint**: model weights, config and tokenizer, so the model can be reloaded exactly.

The architecture is a decoder-only transformer as in GPT-2 (February 2019). Andrej Karpathy's nanoGPT (January 2023) popularised this "smallest complete GPT" style; this version is written independently for the course.

## Code

- `tiny_gpt.py`: `CharTokenizer`, the model (pre-norm blocks, PyTorch's fused causal attention, GPT-2 style initialisation with standard deviation 0.02) and `generate()`. Initialisation matters: with PyTorch's default N(0, 1) embeddings shared with the output layer, the first loss is around 30 instead of ln(V) ≈ 3.6.
- `train.py`: batching, the training loop with a validation split, dropout, **early stopping** (keep the weights with the best validation loss) and `save_checkpoint` / `load_checkpoint`. With only a few kilobytes of text the model starts to memorise after a few hundred steps: watch training loss keep falling while validation loss turns upward.
- `data.txt`: a few kilobytes of original IT-support prose written for the course.

Run `python train.py` for the full run (a minute or two on CPU). The tests train a smaller configuration for 150 steps and assert that the loss falls well below the uniform-guess baseline ln(V), that a reloaded checkpoint produces identical logits, and that generation is reproducible with a seed.

## Exercises

1. Double `n_layers` and compare the validation loss after the same number of steps.
2. Replace the character tokenizer with the BPE tokenizer from lesson 2.

## Run it

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 10-tiny-gpt-training
python train.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Decoder-only transformer LM (GPT-2, 2019)
