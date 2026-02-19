# PyTorch essentials

Module 05 · LLM Fundamentals · lesson 6 of 15

**Goal.** Tensors, autograd, nn.Module and a training loop on a toy task.

## The library most models are written in

**PyTorch** (Meta AI; public release January 2017, 1.0 in December 2018, 2.0 with `torch.compile` in March 2023) provides three things you will use constantly:

1. **Tensors**: n-dimensional arrays like NumPy's, which can live on a GPU.
2. **Autograd**: every operation records how to compute its gradient; `loss.backward()` fills `.grad` for every parameter. No more hand-written backpropagation.
3. **`nn.Module`**: a container for parameters and sub-modules with a `forward()` method, plus optimisers such as `torch.optim.AdamW`.

## The training loop

Every PyTorch training script has the same skeleton:

```python
for step in range(steps):
    pred = model(x)
    loss = loss_fn(pred, y)
    optimizer.zero_grad()   # gradients accumulate otherwise
    loss.backward()         # autograd
    optimizer.step()        # update parameters
```

Use `model.eval()` and `torch.no_grad()` for inference, and `torch.manual_seed` for reproducibility.

## Code

`torch_basics.py` shows tensor creation and broadcasting, an autograd check (d/dx of x³ at 2 is 12), a `LinearRegression` module and a `fit()` loop that recovers known weights from noisy data. Tests confirm the gradient, that the loss falls by orders of magnitude and the learned parameters are close to the truth. The module's `requirements.txt` installs the CPU build of PyTorch.

## Exercises

1. Swap `SGD` for `AdamW` and compare the steps needed.
2. Add a hidden layer and fit `y = sin(x)`.

## Run it

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-pytorch-essentials
python torch_basics.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- PyTorch public release (Jan 2017), 1.0 (Dec 2018)
