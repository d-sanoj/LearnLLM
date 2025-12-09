# Estimation and forecasting

Module 01 · SDLC & Planning Fundamentals · lesson 5 of 6

**Goal.** Story points, planning poker, T-shirt sizing and a Monte Carlo delivery forecast.

## Estimating without fooling yourself

Software estimates are uncertain because the work is. The honest goal is not a single date but a **range with a confidence level** that improves as you learn.

## Techniques

- **Story points**: a relative size (1, 2, 3, 5, 8, 13...) comparing a story with ones you already finished. Points are about effort and uncertainty, not hours.
- **Planning poker** (James Grenning, 2002): each person picks a card privately and everyone reveals together, which avoids anchoring on the first number. Big disagreements start the useful conversation.
- **T-shirt sizes** (S, M, L, XL): good for early roadmaps when numbers feel falsely precise.
- **Throughput forecasting**: look at how many stories you actually finished per week and simulate the future from that history.

## Monte Carlo forecast

Monte Carlo methods (developed in the 1940s) answer "what could happen?" by sampling. `forecast.py` takes past weekly throughputs (stories finished per week), repeatedly samples weeks at random until a backlog of N stories is done, and reports percentiles of the number of weeks. "85% of simulations finish in 9 weeks or fewer" is a more honest statement than "9 weeks".

The simulation is seeded so tests are reproducible.

## Code

`forecast.py` also has `poker_consensus` (do the votes fall within one Fibonacci step of each other?) and `to_tshirt` (map points to a size).

## Exercises

1. Forecast a backlog of 40 stories with throughput `[3, 5, 2, 4, 6]`.
2. Add a `weeks_for_confidence` helper that returns the weeks for a requested percentile.

## Run it

```bash
cd course/01-sdlc-planning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-estimation
python forecast.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Planning poker (2002), Monte Carlo method (1940s)
