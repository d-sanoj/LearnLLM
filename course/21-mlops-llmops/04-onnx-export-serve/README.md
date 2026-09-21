# Export and serve with ONNX

Module 21 · Deployment, MLOps & LLMOps · lesson 4 of 10

**Goal.** Export a tiny PyTorch model to ONNX and compare outputs in ONNX Runtime.

## A portable model format

**ONNX** (Open Neural Network Exchange, announced September 2017) is an open format for model graphs. Exporting a PyTorch model to ONNX lets you serve it with **ONNX Runtime**, which is fast on CPU, small to deploy (no PyTorch in the serving image) and available for many languages and platforms.

The workflow:

1. Put the model in `eval()` mode and export with an example input, naming inputs/outputs and marking **dynamic axes** (e.g. batch size).
2. Validate the file with `onnx.checker`.
3. **Compare outputs** between PyTorch and ONNX Runtime on random inputs: they should agree within a small tolerance (around 1e-5 for float32). Any larger difference means an unsupported or differently-implemented operation.
4. Benchmark latency for your batch sizes.

PyTorch has two exporters: the TorchScript-based one (`dynamo=False`) used here, and the newer `torch.export`-based exporter (`dynamo=True`), which needs the `onnxscript` package. The serving side does not care which produced the file.

Small classifiers (the ticket triage classifier fine-tuned in module 13) are good candidates for ONNX serving; large LLMs are usually served with specialised runtimes instead (next lesson).

## Code

`export_onnx.py` defines a tiny text classifier (embedding bag + MLP over hashed tokens), exports it with a dynamic batch axis and validates it. `serve_onnx.py` wraps an ONNX Runtime session in a predictor and a FastAPI app. Tests check that PyTorch and ONNX Runtime outputs match for several batch sizes, that the API returns labels, and that the ONNX predictor does not import torch.

## Exercises

1. Quantise the ONNX model with `onnxruntime.quantization.quantize_dynamic` and compare size and accuracy.
2. Benchmark batch sizes 1, 8 and 64 for PyTorch vs ONNX Runtime on CPU.

## Run it

```bash
cd course/21-mlops-llmops
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-onnx-export-serve
python export_onnx.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- ONNX (Sep 2017)
