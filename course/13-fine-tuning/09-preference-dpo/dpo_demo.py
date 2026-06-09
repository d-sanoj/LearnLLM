"""DPO loss from scratch, a toy preference-training run and a dry-run TRL config."""

from __future__ import annotations

import copy
from typing import Any

import torch
import torch.nn.functional as F
from torch import nn

VOCAB = ["<s>", "please", "thanks", "now", "do", "it", "</s>"]
IDX = {w: i for i, w in enumerate(VOCAB)}


def encode(words: list[str]) -> torch.Tensor:
    return torch.tensor([IDX[w] for w in words])


PAIRS = [
    (["<s>", "do", "it"], ["please", "thanks", "</s>"], ["now", "now", "</s>"]),
    (["<s>", "do"], ["it", "please", "</s>"], ["it", "now", "</s>"]),
    (["<s>"], ["please", "do", "it", "</s>"], ["do", "it", "now", "</s>"]),
]


class Bigram(nn.Module):
    def __init__(self, vocab: int = len(VOCAB)) -> None:
        super().__init__()
        self.table = nn.Embedding(vocab, vocab)
        nn.init.zeros_(self.table.weight)

    def forward(self, ids: torch.Tensor) -> torch.Tensor:
        return self.table(ids)


def sequence_logprob(
    model: nn.Module, prompt: torch.Tensor, response: torch.Tensor
) -> torch.Tensor:
    ids = torch.cat([prompt, response])
    logits = model(ids[:-1])
    logps = F.log_softmax(logits, dim=-1).gather(1, ids[1:].unsqueeze(1)).squeeze(1)
    mask = torch.zeros_like(logps)
    mask[len(prompt) - 1 :] = 1.0  # only response tokens count
    return (logps * mask).sum()


def dpo_loss(
    pi_w: torch.Tensor,
    pi_l: torch.Tensor,
    ref_w: torch.Tensor,
    ref_l: torch.Tensor,
    beta: float = 0.1,
) -> tuple[torch.Tensor, torch.Tensor]:
    margin = beta * ((pi_w - ref_w) - (pi_l - ref_l))
    return -F.logsigmoid(margin).mean(), margin


def batch_terms(
    policy: nn.Module, ref: nn.Module
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
    pw, pl, rw, rl = [], [], [], []
    for prompt, chosen, rejected in PAIRS:
        p, c, r = encode(prompt), encode(chosen), encode(rejected)
        pw.append(sequence_logprob(policy, p, c))
        pl.append(sequence_logprob(policy, p, r))
        with torch.no_grad():
            rw.append(sequence_logprob(ref, p, c))
            rl.append(sequence_logprob(ref, p, r))
    return torch.stack(pw), torch.stack(pl), torch.stack(rw), torch.stack(rl)


def train(steps: int = 50, beta: float = 0.1, lr: float = 0.5) -> tuple[list[float], float, float]:
    torch.manual_seed(0)
    policy = Bigram()
    ref = copy.deepcopy(policy).eval()
    opt = torch.optim.Adam(policy.parameters(), lr=lr)
    losses = []
    _, margin0 = dpo_loss(*batch_terms(policy, ref), beta=beta)
    for _ in range(steps):
        loss, _ = dpo_loss(*batch_terms(policy, ref), beta=beta)
        opt.zero_grad()
        loss.backward()
        opt.step()
        losses.append(loss.item())
    _, margin = dpo_loss(*batch_terms(policy, ref), beta=beta)
    return losses, float((margin0 > 0).float().mean()), float((margin > 0).float().mean())


def dry_run_config(output_dir: str) -> Any:
    """Build (but do not run) a TRL DPO configuration to inspect its knobs."""
    from trl import DPOConfig

    return DPOConfig(
        output_dir=output_dir,
        beta=0.1,
        loss_type=["sigmoid"],
        learning_rate=5e-7,
        per_device_train_batch_size=2,
        max_length=512,
        report_to=[],
        use_cpu=True,
    )
