"""Byte-level Byte Pair Encoding, trained from scratch."""

from __future__ import annotations

from collections import Counter

Pair = tuple[int, int]


def pair_counts(ids: list[int]) -> Counter[Pair]:
    return Counter(zip(ids, ids[1:], strict=False))


def merge(ids: list[int], pair: Pair, new_id: int) -> list[int]:
    out, i = [], 0
    while i < len(ids):
        if i + 1 < len(ids) and (ids[i], ids[i + 1]) == pair:
            out.append(new_id)
            i += 2
        else:
            out.append(ids[i])
            i += 1
    return out


class BPETokenizer:
    def __init__(self) -> None:
        self.merges: dict[Pair, int] = {}
        self.vocab: dict[int, bytes] = {i: bytes([i]) for i in range(256)}

    def train(self, text: str, num_merges: int) -> BPETokenizer:
        ids = list(text.encode("utf-8"))
        for step in range(num_merges):
            counts = pair_counts(ids)
            if not counts:
                break
            pair = max(counts, key=lambda p: (counts[p], -p[0], -p[1]))
            if counts[pair] < 2:
                break
            new_id = 256 + step
            ids = merge(ids, pair, new_id)
            self.merges[pair] = new_id
            self.vocab[new_id] = self.vocab[pair[0]] + self.vocab[pair[1]]
        return self

    def encode(self, text: str) -> list[int]:
        ids = list(text.encode("utf-8"))
        while len(ids) > 1:
            counts = pair_counts(ids)
            pair = min(counts, key=lambda p: self.merges.get(p, 1 << 30))
            if pair not in self.merges:
                break
            ids = merge(ids, pair, self.merges[pair])
        return ids

    def decode(self, ids: list[int]) -> str:
        return b"".join(self.vocab[i] for i in ids).decode("utf-8", errors="replace")


if __name__ == "__main__":
    tok = BPETokenizer().train("the printer is jammed. the printer is out of paper. " * 20, 30)
    ids = tok.encode("the printer is jammed")
    print(len(b"the printer is jammed"), "bytes ->", len(ids), "tokens")
