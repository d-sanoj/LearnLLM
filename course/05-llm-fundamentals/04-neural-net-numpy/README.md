# A neural network in NumPy

Module 05 · LLM Fundamentals · lesson 4 of 15

**Goal.** Two-layer MLP with manual backprop learns XOR; gradient check test.

## A neural network with nothing hidden

Before using PyTorch it is worth writing one network by hand. A **multi-layer perceptron (MLP)** stacks linear layers with non-linear activations. Training means: compute the output (**forward pass**), measure the error (**loss**), compute how the loss changes with every weight (**gradients**, via the chain rule) and step the weights downhill (**gradient descent**).

Computing gradients layer by layer from the output backwards is **backpropagation**, popularised by Rumelhart, Hinton and Williams in *Nature* (1986).

## XOR

XOR cannot be solved by a single linear layer (Minsky and Papert pointed this out in 1969), but a two-layer network with a hidden non-linearity solves it easily. That makes XOR the "hello world" of neural networks.

## Gradient checking

Hand-written gradients are easy to get wrong. **Numerical gradient checking** nudges each weight by a tiny ε, measures the change in loss, and compares with the analytic gradient. If they agree to many decimal places, the backward pass is right. PyTorch's autograd (next lessons) removes the need to write gradients, but the idea of checking them remains.

## Code

`mlp.py` implements a 2-4-1 network with tanh hidden units, a sigmoid output and binary cross-entropy loss, plus `backward()` and `train()`. Tests verify that training solves XOR from a fixed seed, show that one unlucky initialisation (seed 0 with four hidden units) gets stuck in a poor local minimum while a wider hidden layer succeeds for every seed tried, and that the analytic gradients match numerical ones to within 1e-6.

## Exercises

1. Replace tanh with ReLU and compare convergence.
2. Shrink the hidden layer to 2 units and try several seeds.

## Run it

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-neural-net-numpy
python mlp.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Backpropagation (1986)
