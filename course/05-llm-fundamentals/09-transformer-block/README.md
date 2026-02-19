# The transformer block

Module 05 · LLM Fundamentals · lesson 9 of 15

**Goal.** LayerNorm, residual paths, MLP; assemble a decoder-only GPT block.

## Assembling a GPT block

A decoder-only transformer is a stack of identical **blocks**. Each block has two sub-layers, each wrapped in a residual connection:

```text
x = x + Attention(LayerNorm(x))     # tokens exchange information
x = x + MLP(LayerNorm(x))           # each token is processed on its own
```

- **Residual connections** (He et al., ResNet, December 2015) let gradients flow through deep stacks and let each block learn a small correction.
- **Layer normalisation** (Ba, Kiros and Hinton, July 2016) rescales each token's vector to zero mean and unit variance, then applies a learned scale and shift. GPT-2 (February 2019) moved it to the *input* of each sub-layer ("pre-norm"), which trains more stably than the original post-norm.
- The **MLP** expands to 4× the width, applies GELU (Hendrycks and Gimpel, 2016) and projects back. Most of a model's parameters live here.

GPT-1 (June 2018) and GPT-2 stack these blocks on top of token and learned position embeddings, then a final LayerNorm and a linear layer to vocabulary logits. GPT-2 **ties** the output layer's weights to the input embedding matrix, saving V×d parameters.

## Code

`transformer_block.py` implements `LayerNorm` by hand (tested against `torch.nn.LayerNorm`), the `MLP`, a pre-norm `Block` with causal attention, and a `GPT` module with weight tying. Tests check output shapes, causality, and that the parameter count matches the closed-form formula *12d² + 13d per block*, the same formula used in the memory-estimation lesson.

## Exercises

1. Switch to post-norm and train both in the next lesson; compare the loss curves.
2. Replace GELU with SwiGLU (used by Llama) and recount parameters.

## Run it

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 09-transformer-block
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- LayerNorm (2016), GPT-1 (2018), GPT-2 (Feb 2019)
