# Map of generative models

Module 15 · Image Generation · lesson 1 of 9

**Goal.** GANs, VAEs, autoregressive models and diffusion compared on a toy 2D dataset.

## Four ways to generate data

Every generative model learns to produce samples that look like the training data. The families differ in how they get there:

| Family | Idea | Strengths | Weaknesses |
|---|---|---|---|
| **GAN** (Goodfellow et al., June 2014) | A generator fools a discriminator in a two-player game | Sharp samples, fast sampling | Unstable training, mode collapse, no likelihood |
| **VAE** (Kingma and Welling, 2013) | Encode to a latent distribution, decode back; maximise a likelihood bound | Stable, meaningful latent space | Blurry samples |
| **Autoregressive** | Factorise `p(x) = Π p(x_i given x_<i)` and sample one piece at a time | Exact likelihood; the basis of LLMs | Slow sequential sampling |
| **Diffusion** (2015, practical in 2020) | Learn to reverse a gradual noising process | High quality and diversity, stable training | Many sampling steps (mitigated by better samplers) |

Modern image systems mostly use **latent diffusion** (lesson 6); text uses autoregressive transformers; GANs survive in super-resolution and fast special-purpose generators.

## Code

`compare_models.py` fits three tiny generators to a 2-D "two moons" dataset: an autoregressive model over a discretised grid (`p(x₁)·p(x₂ given x₁)`), a Gaussian mixture (a latent-variable model, the VAE's simpler cousin) and a small GAN in PyTorch. It scores samples with the **energy distance** to held-out data. Diffusion gets the rest of the module. Tests check each model beats a noise baseline and that the autoregressive sampler respects its conditional structure.

## Exercises

1. Increase the GAN's training steps and watch for mode collapse (samples on one moon only).
2. Replace the mixture with a real VAE (encoder, reparameterisation, decoder).

## Run it

```bash
cd course/15-image-generation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-generative-models-map
python compare_models.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- GAN (Jun 2014), VAE (Dec 2013)
